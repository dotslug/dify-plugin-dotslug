from collections.abc import Generator
import re
from typing import Any

import requests
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

API_CHECK_URL = "https://dotslug.com/api/v1/check"
USER_AGENT = "dotslug-dify-plugin/0.1.0"
REQUEST_TIMEOUT = 45
LIST_SPLIT_RE = re.compile(r"[\s,]+")
TLD_RE = re.compile(r"^[a-z]{2,24}$")

TLD_PRESETS = {"core", "brand", "tech", "creator", "all"}
HANDLE_PRESETS = {"core", "dev", "creator", "social", "all"}
HANDLE_PLATFORMS = {
    "x", "github", "npm", "pypi", "youtube", "bluesky", "telegram", "discord",
    "gitlab", "huggingface", "dockerhub", "crates", "rubygems", "homebrew",
    "devto", "hackernews", "substack", "medium", "figma", "dribbble", "gumroad",
    "linktree", "buymeacoffee", "producthunt", "tiktok", "twitch", "pinterest",
    "instagram", "reddit", "linkedin",
}
MAX_BATCH_NAMES = 50


class DotslugAPIError(Exception):
    """Raised when the Dotslug API returns an error or cannot be reached."""


def _headers(api_key: str) -> dict[str, str]:
    headers = {
        "Accept": "application/json",
        "User-Agent": USER_AGENT,
    }
    if api_key.strip():
        headers["Authorization"] = f"Bearer {api_key.strip()}"
    return headers


def _format_error(status_code: int, payload: dict[str, Any]) -> str:
    err = payload.get("error") if isinstance(payload.get("error"), dict) else {}
    msg = err.get("message") or payload.get("message") or f"HTTP {status_code}"
    code = err.get("code")
    prefix = f"{code}: " if isinstance(code, str) and code else ""
    parts = [f"Dotslug API error ({status_code}): {prefix}{msg}"]
    hint = err.get("agentHint")
    if isinstance(hint, str) and hint:
        parts.append(f"Hint: {hint}")
    upgrade_url = err.get("upgradeUrl")
    if isinstance(upgrade_url, str) and upgrade_url:
        parts.append(f"Upgrade: {upgrade_url}")
    account_url = err.get("accountUrl")
    if isinstance(account_url, str) and account_url:
        parts.append(f"Account: {account_url}")
    return "\n".join(parts)


def _request_json(
    method: str,
    api_key: str,
    *,
    params: dict[str, str] | None = None,
    json_body: dict[str, Any] | None = None,
    timeout: int = REQUEST_TIMEOUT,
) -> dict[str, Any]:
    try:
        response = requests.request(
            method,
            API_CHECK_URL,
            params=params,
            json=json_body,
            headers=_headers(api_key),
            timeout=timeout,
        )
    except requests.RequestException as exc:
        raise DotslugAPIError(f"Request to Dotslug failed: {exc}") from exc

    try:
        payload: Any = response.json()
    except ValueError:
        payload = {"message": response.text[:300]}

    if not isinstance(payload, dict):
        payload = {"data": payload}

    if response.status_code >= 400:
        raise DotslugAPIError(_format_error(response.status_code, payload))

    return payload


def validate_api_key(api_key: str) -> dict[str, Any]:
    """Validate an API key with the smallest Core check (1 unit: one name, .com only, no handles)."""
    return _request_json(
        "GET",
        api_key,
        params={"name": "dotslug", "tlds": "com", "handles": "none"},
        timeout=20,
    )


def parse_list(raw: Any) -> list[str]:
    """Split comma-, space- or newline-separated input into a de-duplicated list."""
    seen: list[str] = []
    for token in LIST_SPLIT_RE.split(str(raw or "").strip()):
        if token and token not in seen:
            seen.append(token)
    return seen


def parse_names(raw: Any) -> list[str]:
    names = parse_list(raw)
    if not names:
        raise DotslugAPIError("Provide at least one name.")
    if len(names) > MAX_BATCH_NAMES:
        raise DotslugAPIError(f"At most {MAX_BATCH_NAMES} names are allowed per check_batch call.")
    return names


def parse_tlds(raw: Any) -> list[str]:
    tlds = [token.lower().lstrip(".") for token in parse_list(raw)]
    invalid = [tld for tld in tlds if not TLD_RE.match(tld)]
    if invalid:
        raise DotslugAPIError(f"Invalid TLD(s): {', '.join(invalid)}. Use 2-24 ASCII letters, e.g. com,ai,dev.")
    if len(tlds) > 30:
        raise DotslugAPIError("At most 30 TLDs are allowed per call.")
    return tlds


def parse_handles(raw: Any) -> list[str]:
    handles = [token.lower() for token in parse_list(raw)]
    invalid = [handle for handle in handles if handle not in HANDLE_PLATFORMS]
    if invalid:
        raise DotslugAPIError(
            f"Unsupported platform(s): {', '.join(invalid)}. Supported: {', '.join(sorted(HANDLE_PLATFORMS))}."
        )
    return handles


def _preset(raw: Any, allowed: set[str], label: str) -> str | None:
    value = str(raw or "").strip().lower()
    if not value:
        return None
    if value not in allowed:
        raise DotslugAPIError(f"Invalid {label}: {value}. Use one of {', '.join(sorted(allowed))}.")
    return value


def build_body(
    tool_parameters: dict[str, Any],
    *,
    include_domains: bool = True,
    include_handles: bool = True,
) -> dict[str, Any]:
    """Map Dify tool parameters to a POST /api/v1/check JSON body."""
    body: dict[str, Any] = {"includeDomains": include_domains, "includeHandles": include_handles}
    if include_domains:
        tlds = parse_tlds(tool_parameters.get("tlds"))
        tld_preset = _preset(tool_parameters.get("tld_preset"), TLD_PRESETS, "tld_preset")
        if tlds:
            body["tlds"] = tlds
        elif tld_preset:
            body["tldPreset"] = tld_preset
    if include_handles:
        handles = parse_handles(tool_parameters.get("handles"))
        handle_preset = _preset(tool_parameters.get("handle_preset"), HANDLE_PRESETS, "handle_preset")
        if handles:
            body["handles"] = handles
        elif handle_preset:
            body["handlePreset"] = handle_preset
        if bool(tool_parameters.get("deep_social")):
            body["deepSocial"] = True
    if bool(tool_parameters.get("force_refresh")):
        body["forceRefresh"] = True
    return body


def _three_year_total(quote: dict[str, Any]) -> float | None:
    first = quote.get("firstYearUsd")
    renewal = quote.get("renewalUsd")
    if isinstance(first, (int, float)) and isinstance(renewal, (int, float)):
        return round(first + renewal * 2, 2)
    return None


def _domain_line(domain: dict[str, Any]) -> str:
    name = domain.get("domain", "?")
    status = domain.get("status", "uncertain")
    line = f"- {name}: {status}"
    if status == "available":
        quotes = [q for q in domain.get("registrars") or [] if isinstance(q, dict)]
        best = None
        for quote in quotes:
            total = _three_year_total(quote)
            if total is not None and (best is None or total < best[0]):
                best = (total, quote)
        if best:
            total, quote = best
            line += (
                f" (lowest 3-yr total ${total:.2f} at {quote.get('registrarName')}: "
                f"${quote.get('firstYearUsd')} first year, ${quote.get('renewalUsd')}/yr renewal)"
            )
    reason = domain.get("reason")
    if status == "uncertain" and isinstance(reason, str) and reason:
        line += f" — {reason}"
    return line


def _handle_line(handle: dict[str, Any]) -> str:
    label = handle.get("platformLabel") or handle.get("platform", "?")
    status = handle.get("status", "uncertain")
    line = f"- {label} @{handle.get('handle', '')}: {status}"
    reason = handle.get("reason")
    if status == "uncertain" and isinstance(reason, str) and reason:
        line += f" — {reason}"
    return line


def summarize_result(result: dict[str, Any]) -> str:
    """Concise text summary that keeps the API's three-state verdicts (available / taken / uncertain)."""
    summary = result.get("summary") if isinstance(result.get("summary"), dict) else {}
    lines = [f"Name: {result.get('slug') or result.get('query')}"]
    domains = [d for d in result.get("domains") or [] if isinstance(d, dict)]
    handles = [h for h in result.get("handles") or [] if isinstance(h, dict)]
    if domains:
        lines.append(
            f"Domains: {summary.get('availableDomains', 0)} available, "
            f"{summary.get('takenDomains', 0)} taken, {summary.get('uncertainDomains', 0)} uncertain"
        )
        lines.extend(_domain_line(d) for d in domains)
    if handles:
        lines.append(
            f"Handles: {summary.get('availableHandles', 0)} available, "
            f"{summary.get('takenHandles', 0)} taken, {summary.get('uncertainHandles', 0)} uncertain"
        )
        lines.extend(_handle_line(h) for h in handles)
    return "\n".join(lines)


def summarize_payload(payload: dict[str, Any]) -> str:
    if isinstance(payload.get("results"), list):
        blocks = [summarize_result(r) for r in payload["results"] if isinstance(r, dict)]
        text = "\n\n".join(blocks)
    else:
        text = summarize_result(payload)
    return text + "\n\n'uncertain' means the registry or platform did not give a definitive answer; verify before registering."


def run_check(tool: Tool, json_body: dict[str, Any]) -> Generator[ToolInvokeMessage, None, None]:
    api_key = str(tool.runtime.credentials.get("dotslug_api_key") or "")
    try:
        data = _request_json("POST", api_key, json_body=json_body)
    except DotslugAPIError as exc:
        yield tool.create_text_message(str(exc))
        return
    yield tool.create_text_message(summarize_payload(data))
    yield tool.create_json_message(data)
