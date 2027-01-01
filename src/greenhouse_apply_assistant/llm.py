"""Code-invoked LLM calls via OpenCode Zen, Anthropic-style messages API (D-065, D-044).

stdlib only. The API key comes from the env var ``OPENCODE_API_KEY`` and is never
printed, logged or put in an error message. Model default: ``claude-sonnet-5-5``
(D-044; written ``opencode/claude-sonnet-5-5`` in docs).
"""

import json
import os
import urllib.error
import urllib.request
from typing import Optional

ENDPOINT = "https://opencode.ai/inference/anthropic/v1/messages"
ENV_KEY = "OPENCODE_API_KEY"
DEFAULT_MODEL = "claude-sonnet-5-5"
# Cloudflare in front of Zen returns 403 "error code: 1010" to the default
# "Python-urllib/x.y" User-Agent (browser-signature block). Send a plain UA.
USER_AGENT = "greenhouse-assistant/0.1 (+stdlib urllib)"


class LlmError(RuntimeError):
    """LLM call failed. Message never contains the API key."""


def _http_error_message(exc: urllib.error.HTTPError, key: str) -> str:
    """Status + short body excerpt + hint. Key value scrubbed from excerpt."""
    try:
        raw = exc.read(400).decode("utf-8", "replace")
    except OSError:
        raw = ""
    excerpt = " ".join(raw.split())
    if key:
        excerpt = excerpt.replace(key, "***")
    hint = {
        401: "key rejected (check OPENCODE_API_KEY is the Zen key, no quotes/whitespace)",
        403: "blocked before auth (Cloudflare 1010 = UA/browser-signature; else key lacks access)",
        404: "endpoint or model id not found (see https://opencode.ai/zen/v1/models)",
        429: "rate limited or out of credit",
    }.get(exc.code, "see https://opencode.ai/docs/zen")
    tail = f" body: {excerpt[:200]}" if excerpt else ""
    return f"LLM endpoint returned HTTP {exc.code}; {hint}.{tail}"


def model_id(name: str) -> str:
    """``opencode/claude-sonnet-5-5`` and ``claude-sonnet-5-5`` both mean the API id."""
    return name.split("/", 1)[1] if name.startswith("opencode/") else name


def complete(
    prompt: str,
    *,
    model: str = DEFAULT_MODEL,
    system: Optional[str] = None,
    max_tokens: int = 1024,
    timeout: float = 60,
    endpoint: str = ENDPOINT,
) -> str:
    """One message in, first text block out. Raises LlmError on any failure."""
    key = os.environ.get(ENV_KEY, "").strip()
    if not key:
        raise LlmError(f"{ENV_KEY} is not set in the environment")
    body = {"model": model_id(model), "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}]}
    if system:
        body["system"] = system
    request = urllib.request.Request(
        endpoint,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {key}",
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise LlmError(_http_error_message(exc, key)) from None
    except (urllib.error.URLError, OSError, ValueError) as exc:
        raise LlmError(f"LLM request failed ({type(exc).__name__})") from None
    blocks = payload.get("content") if isinstance(payload, dict) else None
    for block in blocks or []:
        if isinstance(block, dict) and block.get("type") == "text":
            return str(block.get("text", ""))
    raise LlmError("LLM reply had no text block")
