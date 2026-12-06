from __future__ import annotations

import html
import re
from datetime import UTC, datetime
from typing import Any, Literal
from urllib.parse import urlparse, urlunparse

from contracts.models import IdeaCard

TAG_RE = re.compile(r"<[^>]+>")


def clean_html_text(raw: str) -> str:
    text = TAG_RE.sub(" ", html.unescape(raw or ""))
    return " ".join(text.split())


def canonicalize_url(url: str) -> str:
    parsed = urlparse(url.strip())
    scheme = (parsed.scheme or "https").lower()
    netloc = parsed.netloc.lower()
    path = parsed.path.rstrip("/") or "/"
    return urlunparse((scheme, netloc, path, "", "", ""))


def normalize_hackernews(item: dict[str, Any], *, fetched_at: datetime) -> IdeaCard | None:
    item_id = item.get("id")
    title = clean_html_text(str(item.get("title") or ""))
    body = clean_html_text(str(item.get("text") or ""))
    combined = f"{title}. {body}".strip(". ")
    if not item_id or len(combined) < 20:
        return None
    is_show = title.lower().startswith("show hn")
    record_type: Literal["product", "problem"] = "product" if is_show else "problem"
    hn_url = f"https://news.ycombinator.com/item?id={item_id}"
    ts = item.get("time")
    published_at = datetime.fromtimestamp(int(ts), tz=UTC) if ts else None
    parent_id = item.get("parent") or item_id
    return IdeaCard(
        id=f"hn_{item_id}",
        name=title[:200] or f"HN item {item_id}",
        summary=(title or combined)[:500],
        problem=combined[:2000],
        customer="Developers and early adopters on Hacker News",
        niche_tags=["hackernews", "show-hn" if is_show else "ask-hn"],
        stage=None,
        funding_usd=None,
        source="hackernews",
        url=item.get("url") or hn_url,  # type: ignore[arg-type]
        published_at=published_at,
        fetched_at=fetched_at,
        text=combined[:8000],
        record_type=record_type,
        source_identity=canonicalize_url(hn_url),
        license=None,
        attribution=f"Hacker News item {item_id}",
        provenance_group=f"hn_{parent_id}",
    )


def normalize_github(repo: dict[str, Any], *, fetched_at: datetime) -> IdeaCard | None:
    repo_id = repo.get("id")
    full_name = str(repo.get("full_name") or repo.get("name") or "").strip()
    desc = clean_html_text(str(repo.get("description") or ""))
    if not repo_id or not full_name or len(desc) < 15:
        return None
    html_url = str(repo.get("html_url") or f"https://github.com/{full_name}")
    created = repo.get("created_at")
    published_at = datetime.fromisoformat(str(created).replace("Z", "+00:00")) if created else None
    lic = (repo.get("license") or {}).get("spdx_id") if isinstance(repo.get("license"), dict) else None
    topics = [str(t) for t in (repo.get("topics") or [])[:6] if str(t).strip()]
    return IdeaCard(
        id=f"gh_{repo_id}",
        name=full_name[:200],
        summary=desc[:500],
        problem=desc[:2000],
        customer="Software developers and technical teams",
        niche_tags=topics or ["github", "developer-tools"],
        stage=None,
        funding_usd=None,
        source="github",
        url=html_url,  # type: ignore[arg-type]
        published_at=published_at,
        fetched_at=fetched_at,
        text=f"{full_name}: {desc}"[:8000],
        record_type="repository",
        source_identity=canonicalize_url(html_url),
        license=lic,
        attribution=f"GitHub repository {full_name}",
        provenance_group=f"gh_{repo_id}",
    )


def normalize_stackexchange(
    question: dict[str, Any], *, site: str = "softwareengineering", fetched_at: datetime
) -> IdeaCard | None:
    qid = question.get("question_id")
    title = clean_html_text(str(question.get("title") or ""))
    body = clean_html_text(str(question.get("body") or question.get("body_markdown") or ""))
    combined = f"{title}. {body}".strip(". ")
    if not qid or len(combined) < 20:
        return None
    link = str(question.get("link") or f"https://{site}.stackexchange.com/questions/{qid}")
    ts = question.get("creation_date")
    published_at = datetime.fromtimestamp(int(ts), tz=UTC) if ts else None
    tags = [str(t) for t in (question.get("tags") or [])[:6] if str(t).strip()]
    return IdeaCard(
        id=f"se_{site}_{qid}",
        name=title[:200],
        summary=title[:500],
        problem=combined[:2000],
        customer="Practitioners asking on Stack Exchange",
        niche_tags=tags or ["stackexchange", site],
        stage=None,
        funding_usd=None,
        source="stackexchange",
        url=link,  # type: ignore[arg-type]
        published_at=published_at,
        fetched_at=fetched_at,
        text=combined[:8000],
        record_type="question",
        source_identity=canonicalize_url(link),
        license="CC BY-SA 4.0",
        attribution=f"Stack Exchange ({site}) question {qid}",
        provenance_group=f"se_{site}_{qid}",
    )
