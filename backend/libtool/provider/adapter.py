"""The adapter (S-10; CLAUDE_V3.md 4.5, 4.6): one call to Claude as at most two attempts within the deadlines (D-34),
each attempt classified, costed, logged and told to the caller once, without secrets or content.

Before any attempt a model without a price row is refused and the request goes through the contract. Each attempt runs
under a wall clock of `attempt_timeout_s`, also httpx2's read wait; its outcome comes from the classifier, and the
policy says whether a second attempt follows and after what wait. A cancelled attempt is logged and told, and its
cancellation re-raised; a failure the classifier does not know is a bug and propagates. The log line (logger
`libtool.provider`, S-38's formatter) holds named fields only: never the request's images or texts, the output or the
key; the API's own error body is logged as parsed, and any other body, JSON or not, only by its status and kind
(`not_api`), never its content (decision 4 (b) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r25]); the formatter's redaction
applies to every field.
"""

import asyncio
import logging
import random
import time
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass

import pydantic

from libtool.provider.classify import CANCELLED, UNBILLED, classify_failure, classify_response, read_envelope
from libtool.provider.client import ProviderClient, Reply, output_schema
from libtool.provider.contract import build_arguments
from libtool.provider.policy import MAX_ATTEMPTS, second_attempt_wait
from libtool.provider.pricing import PricingError, cost_micro_usd
from libtool.provider.types import CallRequest, Classification, Code, Outcome, Usage
from libtool.settings import Settings

logger = logging.getLogger("libtool.provider")


@dataclass(frozen=True)
class Attempt:
    """One attempt as the attempt log will keep it (S-22): its outcome and what the response said about itself; its
    thinking and redacted-thinking blocks counted, never read, None without a message (Q2 (a) of [DOC r37])."""

    number: int
    classification: Classification
    duration_s: float
    request_id: str | None = None
    workspace_id: str | None = None
    returned_model: str | None = None
    usage: Usage | None = None
    cost_micro_usd: int | None = None
    thinking_blocks: int | None = None

    @property
    def unpriced(self) -> bool:
        """True when it may have been billed and nobody knows how much: a silence, a lost connection, a cancel."""
        return self.cost_micro_usd is None and self.classification.kind not in UNBILLED


@dataclass(frozen=True)
class CallResult:
    """A call's end: the last attempt's outcome and code, the parsed output only when it is ok, and every attempt."""

    outcome: Outcome
    code: Code | None
    parsed: pydantic.BaseModel | None
    attempts: tuple[Attempt, ...]

    @property
    def cost_micro_usd(self) -> int:
        """What is known of the cost; `unpriced_attempts` says how much is not (I-66)."""
        return sum(attempt.cost_micro_usd or 0 for attempt in self.attempts)

    @property
    def unpriced_attempts(self) -> int:
        return sum(attempt.unpriced for attempt in self.attempts)


class Adapter:
    """Calls Claude through one provider client; S-11 builds the requests, S-21 and S-22 own jobs and storage."""

    def __init__(
        self,
        settings: Settings,
        client: ProviderClient,
        *,
        rng: random.Random | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        clock: Callable[[], float] | None = None,
    ) -> None:
        # `clock` measures the time spent for the policy and the attempt log; a test moves it on to reach the call
        # deadline without waiting. Each attempt's wall clock is asyncio's own and is never replaced.
        self._provider = settings.provider
        self._proxy = settings.provider_proxy_url is not None
        self._client = client
        self._rng = rng if rng is not None else random.SystemRandom()
        self._sleep = sleep
        self._clock = clock if clock is not None else time.monotonic

    async def call(
        self, request: CallRequest, *, label: str, on_attempt: Callable[[Attempt], None] | None = None
    ) -> CallResult:
        """One call; `label` names it in the log (such as "metadata" or "abstract page 0"), never its content.
        `on_attempt` is told each attempt the moment it is final, a cancelled one too, on the event loop: what was paid
        for is known even when the call never ends (I-99)."""
        if request.model not in self._provider.prices.models:
            raise PricingError(f"the price table has no row for {request.model}")
        arguments = build_arguments(request, json_schema=output_schema)
        started = self._clock()
        attempts: list[Attempt] = []
        parsed: pydantic.BaseModel | None = None
        for number in range(1, MAX_ATTEMPTS + 1):
            attempt, parsed = await self._attempt(arguments, request, number, label, on_attempt)
            attempts.append(attempt)
            wait = second_attempt_wait(
                attempt.classification,
                attempt=number,
                elapsed_s=self._clock() - started,
                provider=self._provider,
                rng=self._rng,
            )
            if wait is None:
                break
            await self._sleep(wait)
        last = attempts[-1].classification
        return CallResult(last.outcome, last.code, parsed if last.outcome is Outcome.OK else None, tuple(attempts))

    async def _attempt(
        self,
        arguments: Mapping[str, object],
        request: CallRequest,
        number: int,
        label: str,
        on_attempt: Callable[[Attempt], None] | None,
    ) -> tuple[Attempt, pydantic.BaseModel | None]:
        model, began = request.model, self._clock()

        def final(attempt: Attempt, error_body: object = None) -> Attempt:
            self._log(label, model, attempt, error_body)
            if on_attempt is not None:
                on_attempt(attempt)
            return attempt

        try:
            async with asyncio.timeout(self._provider.attempt_timeout_s):
                reply = await self._client.send(arguments, request.output_format)
        except asyncio.CancelledError:
            final(Attempt(number, CANCELLED, self._clock() - began))
            raise
        except Exception as error:  # a failure without a response: the classifier names it, or it is a bug
            classification = classify_failure(error, proxy_configured=self._proxy)
            if classification is None:
                raise
            return final(Attempt(number, classification, self._clock() - began)), None
        attempt = self._answered(reply, model, number, self._clock() - began)
        # Only the API's own error body is logged: any other body, JSON or not (kind `not_api`), keeps just its status
        # and kind, since a proxy's or firewall's page can name an account (decision 4 (b) of [DOC r25]; I-50).
        own_error = reply.status >= 300 and attempt.classification.kind != "not_api"
        final(attempt, reply.body if own_error else None)
        return attempt, reply.parsed if attempt.classification.outcome is Outcome.OK else None

    def _answered(self, reply: Reply, model: str, number: int, duration_s: float) -> Attempt:
        classification = classify_response(
            reply.status,
            reply.headers,
            reply.body,
            schema_valid=reply.schema_valid,
            retry_after_max_s=self._provider.retry_after_max_s,
        )
        envelope = read_envelope(reply.body) if 200 <= reply.status < 300 else None
        usage = envelope.usage if envelope is not None else None
        return Attempt(
            number,
            classification,
            duration_s,
            request_id=reply.headers.get("request-id"),
            workspace_id=reply.headers.get("anthropic-workspace-id"),
            returned_model=envelope.model if envelope is not None else None,
            usage=usage,
            cost_micro_usd=self._cost(model, usage),
            thinking_blocks=envelope.thinking_blocks if envelope is not None else None,
        )

    def _cost(self, model: str, usage: Usage | None) -> int | None:
        if usage is None:
            return None
        try:
            return cost_micro_usd(
                self._provider.prices,
                model,
                input_tokens=usage.input_tokens,
                output_tokens=usage.output_tokens,
                cache_creation_input_tokens=usage.cache_creation_input_tokens or 0,
                cache_read_input_tokens=usage.cache_read_input_tokens or 0,
                # The request asks for global (D-32); a response without the field is priced as what was asked.
                inference_geo=usage.inference_geo or "global",
            )
        except PricingError:  # a geography the table cannot price: logged as no cost, never as zero
            return None

    def _log(self, label: str, model: str, attempt: Attempt, error_body: object) -> None:
        c, usage = attempt.classification, attempt.usage
        fields: dict[str, object] = {
            "label": label,
            "attempt": attempt.number,
            "model": model,
            "returned_model": attempt.returned_model,
            "outcome": c.outcome.value,
            "code": c.code.value if c.code is not None else None,
            "kind": c.kind,
            "http_status": c.http_status,
            "error_type": c.error_type,
            "error_code": c.error_code,
            "stop_reason": c.stop_reason,
            "refusal_category": c.refusal_category,
            "request_id": attempt.request_id,
            "workspace_id": attempt.workspace_id,
            "service_tier": usage.service_tier if usage is not None else None,
            "inference_geo": usage.inference_geo if usage is not None else None,
            "input_tokens": usage.input_tokens if usage is not None else None,
            "output_tokens": usage.output_tokens if usage is not None else None,
            "cache_creation_input_tokens": usage.cache_creation_input_tokens if usage is not None else None,
            "cache_read_input_tokens": usage.cache_read_input_tokens if usage is not None else None,
            "thinking_tokens": usage.thinking_tokens if usage is not None else None,
            "thinking_blocks": attempt.thinking_blocks,
            "cost_micro_usd": attempt.cost_micro_usd,
            "duration_ms": round(attempt.duration_s * 1000),
            "retry_after_s": c.retry_after_s,
        }
        if error_body is not None:
            fields["error_body"] = error_body
        if c.outcome is Outcome.OK:
            logger.info("provider attempt", extra=fields)
        else:
            logger.warning("provider attempt", extra=fields)
