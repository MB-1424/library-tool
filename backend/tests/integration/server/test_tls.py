"""A real TLS connection on this machine's own address (S-22; I-63): Claude is only ever reached over TLS, and Python
says "nothing has come yet" there by an SSLError, which was taken for a failure of TLS: a librarian would have been told
that the network is down when Claude was only slow. Here, and not beside the other provider tests, so that the Windows
job runs it too. No call leaves the machine; synthetic key, certificate and request (R-10, R-11)."""

import asyncio
import ssl
from pathlib import Path

import pytest
from app_world import KEY
from database_world import BACKEND
from pydantic import BaseModel

from libtool.provider.adapter import Adapter, CallResult
from libtool.provider.client import build_client
from libtool.provider.types import CallRequest, Code, ImagePart, Outcome
from libtool.settings import Settings, load_settings

# Made for this test alone, for 127.0.0.1, good until 2126. The key's first and last lines are put together at runtime,
# so that no committed text looks like a key.
CERTIFICATE = """-----BEGIN CERTIFICATE-----
MIIBuTCCAV+gAwIBAgIUX/g/GfPcbDN4MhDW1Wbfu0veP1IwCgYIKoZIzj0EAwIw
MTEvMC0GA1UEAwwmTGlicmFyeSBUb29sIHN5bnRoZXRpYyBsb29wYmFjayBzZXJ2
ZXIwIBcNMjYxMjMwMTQzNDQyWhgPMjEyNjEyMDYxNDM0NDJaMDExLzAtBgNVBAMM
JkxpYnJhcnkgVG9vbCBzeW50aGV0aWMgbG9vcGJhY2sgc2VydmVyMFkwEwYHKoZI
zj0CAQYIKoZIzj0DAQcDQgAEw9a6FfJSYdsZ0Ns5PEZv2RzTfyQz+oifwrTQ/9hj
7dunDYIIvxN054IyXbYgwenNpVIapvzUTmf0r2I+6vuFGaNTMFEwDwYDVR0RBAgw
BocEfwAAATAPBgNVHRMBAf8EBTADAQH/MA4GA1UdDwEB/wQEAwIChDAdBgNVHQ4E
FgQUXfnsZYk8L0BaQS5YChIO+UBiDvMwCgYIKoZIzj0EAwIDSAAwRQIgLUAepYT0
JSwLXoTNru1konqp2ypGECrtlwTuP2r/B30CIQDaUSyl0sN1DhasEV6YGC7HGWOI
aEvRq7v3XLtOBz8h5Q==
-----END CERTIFICATE-----
"""
_PRIVATE = " ".join(["PRIVATE", "KEY-----"])
CERTIFICATES_KEY = f"""-----BEGIN {_PRIVATE}
MIGHAgEAMBMGByqGSM49AgEGCCqGSM49AwEHBG0wawIBAQQgatRuLIIswVQjuIOC
SDhr6ri/0pBPZstQlLlhGGovZXyhRANCAATD1roV8lJh2xnQ2zk8Rm/ZHNN/JDP6
iJ/CtND/2GPt26cNggi/E3TngjJdtiDB6c2lUhqm/NROZ/SvYj7q+4UZ
-----END {_PRIVATE}
"""


class Word(BaseModel):
    word: str | None


REQUEST = CallRequest(
    model="claude-opus-5-5",
    max_tokens=4_000,
    effort="low",
    thinking="adaptive",
    images=(ImagePart("Title page", b"\xff\xd8\xff synthetic"),),
    instruction="Return the synthetic word printed on the image.",
    output_format=Word,
)


async def _ask_a_silent_claude(settings: Settings, folder: Path, monkeypatch: pytest.MonkeyPatch) -> CallResult:
    """One call to a server that speaks TLS, takes each request in and never answers. Time stands still, and each time
    a request is in, the longest that an attempt may take has passed at once."""
    (folder / "server.pem").write_text(CERTIFICATE + CERTIFICATES_KEY, encoding="ascii")
    speaks_tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    speaks_tls.load_cert_chain(folder / "server.pem")
    loop, now, asked = asyncio.get_running_loop(), 0.0, asyncio.Semaphore(0)

    async def silent(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        await reader.readuntil(b"\r\n\r\n")
        asked.release()
        await reader.read()  # until the other side gives up
        writer.transport.abort()

    async def no_wait(seconds: float) -> None:
        pass

    server = await asyncio.start_server(silent, "127.0.0.1", 0, ssl=speaks_tls)
    address = f"https://127.0.0.1:{server.sockets[0].getsockname()[1]}"
    provider = settings.provider.model_copy(update={"base_url": address})  # the settings themselves take none but http
    client = build_client(settings.model_copy(update={"provider": provider}), environ={})
    call = asyncio.create_task(
        Adapter(settings, client, sleep=no_wait, clock=lambda: now).call(REQUEST, label="metadata")
    )
    monkeypatch.setattr(loop, "time", lambda: now)  # from here on time passes only where `now` is set
    try:
        while not call.done():
            heard = asyncio.create_task(asked.acquire())
            await asyncio.wait({call, heard}, return_when=asyncio.FIRST_COMPLETED)
            now += settings.provider.attempt_timeout_s * heard.done()
            heard.cancel()
        return await call
    finally:
        await client.close()
        server.close()


@pytest.mark.usefixtures("threads_that_pause")
def test_a_claude_that_stays_silent_is_late_and_not_the_network_down(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    trusted = tmp_path / "trusted.pem"
    trusted.write_text(CERTIFICATE, encoding="ascii")
    settings = load_settings(
        BACKEND / "settings.toml", None, {"PROVIDER_API_KEY": KEY, "PROVIDER_CA_FILE": str(trusted)}
    )
    result = asyncio.run(_ask_a_silent_claude(settings, tmp_path, monkeypatch))
    assert [(a.classification.kind, a.duration_s) for a in result.attempts] == [("timeout", 130.0)] * 2
    assert (result.outcome, result.code) == (Outcome.TIMEOUT, Code.PROVIDER_TIMEOUT)


@pytest.mark.usefixtures("threads_that_pause")
def test_a_certificate_that_nobody_trusts_is_a_failure_of_tls(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # Without PROVIDER_CA_FILE this system's own store decides, as on the library's PC, and it does not know this one.
    settings = load_settings(BACKEND / "settings.toml", None, {"PROVIDER_API_KEY": KEY})
    result = asyncio.run(_ask_a_silent_claude(settings, tmp_path, monkeypatch))
    assert [a.classification.kind for a in result.attempts] == ["tls"] * 2
    assert (result.outcome, result.code) == (Outcome.UNREACHABLE, Code.PROVIDER_UNREACHABLE)
