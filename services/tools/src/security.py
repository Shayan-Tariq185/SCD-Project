from __future__ import annotations

import ipaddress
import re
import socket
from urllib.parse import urlparse

ALLOWED_FETCH_DOMAINS = frozenset(
    {
        "hacker-news.firebaseio.com",
        "api.github.com",
        "api.stackexchange.com",
    }
)

ALLOWED_LLM_DOMAINS = frozenset({"generativelanguage.googleapis.com"})

MAX_PAYLOAD_BYTES = 512 * 1024  # 512 KiB cap per external response

INJECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("ignore_instructions", re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions?", re.I)),
    ("system_role_override", re.compile(r"(^|\n)\s*(system|developer|assistant)\s*:", re.I)),
    ("chatml_delimiter", re.compile(r"<\|im_(start|end)\|>|<\|system\|>", re.I)),
    ("tool_escalation", re.compile(r"\b(call_tool|execute_shell|run_command|override_verdict)\b", re.I)),
)


class SecurityPolicyError(ValueError):
    """Raised when a URL, resolved IP, or redirect violates M5 egress policy."""


def _is_blocked_ip(ip_str: str) -> bool:
    addr = ipaddress.ip_address(ip_str)
    return (
        addr.is_private
        or addr.is_loopback
        or addr.is_link_local
        or addr.is_multicast
        or addr.is_reserved
        or addr.is_unspecified
    )


def validate_outbound_url(
    url: str,
    *,
    allowed_domains: frozenset[str] = ALLOWED_FETCH_DOMAINS,
    resolve_dns: bool = True,
) -> str:
    """Validate HTTPS scheme, allowlisted host, no credentials, and non-private resolved IPs."""
    parsed = urlparse(url)
    if parsed.scheme != "https":
        raise SecurityPolicyError("Only HTTPS URLs are permitted")
    if parsed.username or parsed.password:
        raise SecurityPolicyError("Embedded URL credentials are forbidden")
    host = (parsed.hostname or "").lower()
    if not host or host not in allowed_domains:
        raise SecurityPolicyError(f"Domain '{host}' is not in the M5 allowlist")

    if resolve_dns:
        try:
            infos = socket.getaddrinfo(host, parsed.port or 443, type=socket.SOCK_STREAM)
        except socket.gaierror as exc:
            raise SecurityPolicyError(f"DNS resolution failed for '{host}'") from exc
        if not infos:
            raise SecurityPolicyError(f"No IP addresses resolved for '{host}'")
        for info in infos:
            ip_str = str(info[4][0])
            if _is_blocked_ip(ip_str):
                raise SecurityPolicyError(f"Blocked non-public IP '{ip_str}' for '{host}'")
    return url


def sanitize_untrusted_text(text: str) -> tuple[str, dict[str, object]]:
    """Neutralize model-directed instruction patterns while preserving evidence text."""
    matched: list[str] = []
    cleaned = text
    for name, pattern in INJECTION_PATTERNS:
        if pattern.search(cleaned):
            matched.append(name)
            cleaned = pattern.sub("[REDACTED_DIRECTIVE]", cleaned)
    audit = {
        "untrusted": True,
        "sanitized": bool(matched),
        "blocked_patterns": matched,
    }
    return cleaned, audit
