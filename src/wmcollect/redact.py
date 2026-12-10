"""Remove credential material from URLs and headers before anything is stored."""

from __future__ import annotations

from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

SECRET_QUERY = {
    "api_key",
    "apikey",
    "token",
    "key",
    "subscription-key",
    "subscription_key",
    "license_key",
    "access_token",
    "registrationkey",
    "appname",
}
SECRET_HEADERS = {
    "authorization",
    "x-api-key",
    "x-key",
    "x-cg-demo-api-key",
    "x-windy-api-key",
    "x-ucdp-access-token",
    "ocp-apim-subscription-key",
}


def redact_url(url: str, secrets: list[str] | None = None) -> str:
    parts = urlsplit(url)
    pairs = parse_qsl(parts.query, keep_blank_values=True)
    redacted = []
    for key, value in pairs:
        if key.lower() in SECRET_QUERY or _is_secret(value, secrets):
            redacted.append((key, "REDACTED"))
        else:
            redacted.append((key, value))
    path = parts.path
    for secret in secrets or []:
        if secret and secret in path:
            path = path.replace(secret, "REDACTED")
    return urlunsplit((parts.scheme, parts.netloc, path, urlencode(redacted), parts.fragment))


def redact_headers(headers: dict[str, str] | None, secrets: list[str] | None = None) -> dict[str, str]:
    if not headers:
        return {}
    clean: dict[str, str] = {}
    for key, value in headers.items():
        if key.lower() in SECRET_HEADERS or _is_secret(value, secrets):
            clean[key] = "REDACTED"
        else:
            clean[key] = value
    return clean


def _is_secret(value: str, secrets: list[str] | None) -> bool:
    if not value or not secrets:
        return False
    return any(secret and secret in value for secret in secrets)
