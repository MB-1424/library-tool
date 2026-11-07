"""The request contract (S-10; CLAUDE_V3.md 4.5, D-32): a CallRequest becomes the keyword arguments of the SDK's
`messages.with_raw_response.create`, exactly as the plan states them and nothing more.

Pure and SDK-free (R-24): the output model's JSON schema comes from the function the caller passes in, the client's
`output_schema` (the SDK's public `anthropic.transform_schema`; decision 1 (b) of CLAUDE_V3_HISTORY.md [DOC r24]),
and goes out as `output_config.format`; the client sends the arguments unchanged. Every image is a base64 JPEG block
after its text label, with `transformations: {"oversized_image": "error"}`, and the instruction comes after the
images (4.4). Never sent: `temperature`, `top_p`, `top_k`, a prefill, `system`, `tools`, `tool_choice`,
`cache_control`, `fallbacks`, `stop_sequences`, `metadata`, `speed` or the SDK's `parse` argument `output_format`.
`inference_geo` goes through `extra_body`, as the S-10 spec decided it while the call was `parse`, which takes no such
argument (CLAUDE_V3_HISTORY.md [DOC r20]). A request the contract refuses is a bug in the caller and is never sent.
"""

import base64
import re
from collections.abc import Callable, Mapping

from pydantic import BaseModel

from libtool.provider.types import CallRequest

# Fixed by D-32, never tunables.
SERVICE_TIER = "standard_only"
INFERENCE_GEO = "global"
OVERSIZED_IMAGE = "error"
# Limits every call keeps. Above 21,333 output tokens the SDK requires streaming, which D-32 does not use
# (F8 of [S-36 FINDINGS]); above 20 images the API lowers each image's limit, a base64 image may hold 10 MB, and a
# request 32 MB, of which 2 MB stay free here for the text, the schema and the JSON around them (F4).
MAX_TOKENS_CEILING = 21_333
MAX_IMAGES = 20
MAX_IMAGE_BASE64_BYTES = 10_000_000
MAX_REQUEST_BASE64_BYTES = 30_000_000
EFFORTS = ("low", "medium", "high", "xhigh", "max")
# Sonnet's lowest thinking mode: the API refuses it at effort xhigh or max (F7 of [S-36 FINDINGS]).
BETWEEN_TOOLS_MODELS = "claude-sonnet-"
BETWEEN_TOOLS_EFFORTS = ("low", "medium", "high")
_MODEL_ID = re.compile(r"claude-[a-z0-9]+(-[a-z0-9]+)*")
_JPEG = b"\xff\xd8\xff"


class ContractError(ValueError):
    """A request the contract refuses before any call; the message names the rule, never the request's text."""


def build_arguments(
    call: CallRequest, *, json_schema: Callable[[type[BaseModel]], Mapping[str, object]]
) -> dict[str, object]:
    """The keyword arguments for `messages.with_raw_response.create`. `json_schema` gives the output model's schema for
    `output_config.format`; it runs only once the request has passed every check."""
    _check(call)
    content: list[dict[str, object]] = []
    for image in call.images:
        data = base64.b64encode(image.jpeg).decode("ascii")
        content.append({"type": "text", "text": image.label})
        content.append(
            {
                "type": "image",
                "source": {"type": "base64", "media_type": "image/jpeg", "data": data},
                "transformations": {"oversized_image": OVERSIZED_IMAGE},
            }
        )
    content.append({"type": "text", "text": call.instruction})
    output_format = {"type": "json_schema", "schema": dict(json_schema(call.output_format))}
    return {
        "model": call.model,
        "max_tokens": call.max_tokens,
        "messages": [{"role": "user", "content": content}],
        "output_config": {"effort": call.effort, "format": output_format},
        "thinking": {"type": call.thinking},
        "service_tier": SERVICE_TIER,
        "extra_body": {"inference_geo": INFERENCE_GEO},
    }


def _check(call: CallRequest) -> None:
    if not isinstance(call.model, str) or not _MODEL_ID.fullmatch(call.model):
        raise ContractError("the model must be an exact model id such as claude-sonnet-5-5")
    if type(call.max_tokens) is not int or not 1 <= call.max_tokens <= MAX_TOKENS_CEILING:
        raise ContractError(f"max_tokens must be a whole number from 1 to {MAX_TOKENS_CEILING}")
    if call.effort not in EFFORTS:
        raise ContractError("the effort must be one of low, medium, high, xhigh and max")
    if call.thinking == "between_tools":
        if not call.model.startswith(BETWEEN_TOOLS_MODELS) or call.effort not in BETWEEN_TOOLS_EFFORTS:
            raise ContractError("between_tools thinking is for a Sonnet model at effort low, medium or high only")
    elif call.thinking != "adaptive":
        raise ContractError("the thinking mode must be adaptive or between_tools")
    if not isinstance(call.output_format, type) or not issubclass(call.output_format, BaseModel):
        raise ContractError("output_format must be a Pydantic model class")
    if not 1 <= len(call.images) <= MAX_IMAGES:
        raise ContractError(f"a call carries 1 to {MAX_IMAGES} images")
    total = 0
    for image in call.images:
        if not isinstance(image.label, str) or not image.label.strip():
            raise ContractError("every image needs a text label")
        if not isinstance(image.jpeg, bytes) or not image.jpeg.startswith(_JPEG):
            raise ContractError("every image must be a JPEG (S-09 normalizes it)")
        size = 4 * -(-len(image.jpeg) // 3)  # base64 length: 4 characters per 3 bytes, padded
        if size > MAX_IMAGE_BASE64_BYTES:
            raise ContractError(f"an image is over {MAX_IMAGE_BASE64_BYTES:,} bytes as base64")
        total += size
    if total > MAX_REQUEST_BASE64_BYTES:
        raise ContractError(f"the images are over {MAX_REQUEST_BASE64_BYTES:,} bytes as base64 together")
    if not isinstance(call.instruction, str) or not call.instruction.strip():
        raise ContractError("the instruction must not be blank")
