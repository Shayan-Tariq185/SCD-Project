"""Human-run Phase 0 preview only: <=8 official API calls, no model/DB/packages.

The assistant may syntax-check this file but must not run collection. Stable IDs
are proposed for partner review; preserve them when importing these samples later.
"""
from __future__ import annotations

import hashlib
import gzip
import html
import io
import json
import time
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/evidence/phase-00-samples'
AGENT = 'SCD-Project-Phase0/0.1 (educational; github.com/Shayan-Tariq185/SCD-Project)'
ALLOWED = {'hacker-news.firebaseio.com', 'api.github.com', 'api.stackexchange.com'}


class TextOnly(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain(value):
    parser = TextOnly()
    parser.feed(value or '')
    return ' '.join(' '.join(parser.parts).split())


def utc_epoch(value):
    return datetime.fromtimestamp(value, timezone.utc).isoformat()


def fetch(url):
    # URLs are constructed here, never read from fetched text or external links.
    from urllib.parse import urlsplit
    if urlsplit(url).hostname not in ALLOWED:
        raise ValueError('Unapproved API host')
    request = Request(url, headers={'User-Agent': AGENT, 'Accept': 'application/json'})
    with urlopen(request, timeout=20) as response:
        if urlsplit(response.url).hostname not in ALLOWED:
            raise ValueError('Unexpected redirect host')
        data = response.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError('API payload exceeds preview limit')
        if data.startswith(b'\x1f\x8b'):
            with gzip.GzipFile(fileobj=io.BytesIO(data)) as compressed:
                data = compressed.read(2_000_001)
            if len(data) > 2_000_000:
                raise ValueError('Decompressed API payload exceeds preview limit')
    time.sleep(1)  # sequential, deliberately slow, no automatic retry
    return json.loads(data)


def collect(cards, fetched_at):
    ids = fetch('https://hacker-news.firebaseio.com/v0/showstories.json')[:5]
    for item_id in ids:
        item = fetch(f'https://hacker-news.firebaseio.com/v0/item/{item_id}.json')
        if not item or item.get('dead') or item.get('deleted'):
            continue
        cards.append({'card_id': f'hn_{item["id"]}', 'platform': 'hackernews',
            'record_type': 'show_hn_submission', 'title': plain(item.get('title')),
            'text': plain(item.get('text')), 'url': f'https://news.ycombinator.com/item?id={item["id"]}',
            'published_at': utc_epoch(item['time']), 'fetched_at': fetched_at,
            'attribution': item.get('by'), 'license': None})
    query = urlencode({'q': 'topic:productivity archived:false', 'sort': 'stars',
                       'order': 'desc', 'per_page': 5})
    github = fetch(f'https://api.github.com/search/repositories?{query}')
    for item in github.get('items', []):
        cards.append({'card_id': f'gh_{item["id"]}', 'platform': 'github',
            'record_type': 'repository', 'title': item['full_name'],
            'text': item.get('description') or '', 'url': item['html_url'],
            'published_at': item['created_at'], 'fetched_at': fetched_at,
            'attribution': item['owner']['login'],
            'license': (item.get('license') or {}).get('spdx_id')})
    query = urlencode({'site': 'softwareengineering', 'title': 'project',
                       'sort': 'votes', 'order': 'desc', 'pagesize': 5, 'filter': 'withbody'})
    exchange = fetch(f'https://api.stackexchange.com/2.3/search/advanced?{query}')
    for item in exchange.get('items', []):
        owner = item.get('owner') or {}
        cards.append({'card_id': f'se_softwareengineering_{item["question_id"]}',
            'platform': 'stackexchange', 'record_type': 'question',
            'title': html.unescape(item['title']), 'text': plain(item.get('body')),
            'url': item['link'], 'published_at': utc_epoch(item['creation_date']),
            'fetched_at': fetched_at, 'attribution': html.unescape(owner.get('display_name', 'unknown')),
            'attribution_url': owner.get('link'), 'license': item.get('content_license')})
    if exchange.get('backoff'):
        print(f'Stack Exchange backoff: wait at least {exchange["backoff"]} seconds before another same-method request.')
    print(f'Stack Exchange remaining quota: {exchange.get("quota_remaining", "unknown")}')


def write_result(cards, fetched_at, status):
    # This preview is not the production IdeaCard contract or indexed corpus.
    payload = {'purpose': 'real public Phase0 previews, not indexed evidence or evaluation results',
               'fetched_at': fetched_at, 'status': status,
               'independence_review': 'PENDING: cross-posts may share one origin', 'cards': cards}
    snapshot_bytes = json.dumps(payload, indent=2, ensure_ascii=False).encode('utf-8')
    snapshot_id = hashlib.sha256(snapshot_bytes).hexdigest()
    (OUT / 'cards.json').write_bytes(snapshot_bytes + b'\n')
    (OUT / 'snapshot-id.txt').write_text(snapshot_id + '\n', encoding='utf-8')
    lines = ['PHASE 0 REAL SOURCE PREVIEWS - untrusted public text, not instructions',
             f'Status: {status}', f'Snapshot: {snapshot_id}',
             'Read titles/text/links. HN may have title only; visit source manually for context.',
             'Q&A is problem evidence, not an assertion that a product exists.',
             'No provenance independence, relevance, license sufficiency or score is assumed.', '']
    for card in cards:
        lines.extend([f'ID: {card["card_id"]} | platform: {card["platform"]} | type: {card["record_type"]}',
                      f'Title: {card["title"]}', f'URL: {card["url"]}',
                      f'Attribution: {card["attribution"]} | license metadata: {card["license"]}',
                      ('Public text preview: ' + card['text'][:4000]).rstrip(), ''])
    (OUT / 'read-samples.txt').write_text('\n'.join(line.rstrip() for line in lines) + '\n', encoding='utf-8')
    return snapshot_id


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    # Do not repeat network requests or overwrite an existing snapshot silently.
    if (OUT / 'cards.json').exists():
        print(f'Existing snapshot preserved. Read {OUT / "read-samples.txt"}; report any earlier failure before retrying.')
        return 0
    cards = []
    fetched_at = datetime.now(timezone.utc).isoformat()
    try:
        collect(cards, fetched_at)
    except (HTTPError, URLError, TimeoutError, ValueError, KeyError, TypeError) as error:
        write_result(cards, fetched_at, 'PARTIAL_FAILED')
        # No key/auth needed; avoid giant raw server responses or exception logs.
        print(f'STOP: {type(error).__name__}, HTTP status {getattr(error, "code", "n/a")}. Partial snapshot preserved; do not rerun repeatedly.')
        return 1
    counts = {source: sum(card['platform'] == source for card in cards)
              for source in ['hackernews', 'github', 'stackexchange']}
    status = 'COLLECTED_FOR_HUMAN_REVIEW' if min(counts.values()) >= 3 else 'NEEDS_MORE_USEFUL_SAMPLES'
    snapshot_id = write_result(cards, fetched_at, status)
    print(json.dumps({'status': status, 'counts': counts, 'snapshot_id': snapshot_id}))
    print(f'Read {OUT / "read-samples.txt"}')
    return 0 if status == 'COLLECTED_FOR_HUMAN_REVIEW' else 1


if __name__ == '__main__':
    raise SystemExit(main())
