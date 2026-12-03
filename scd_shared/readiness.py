import asyncio

import httpx


async def check_http(urls: dict[str, str]) -> dict[str, bool]:
    async with httpx.AsyncClient(timeout=2, follow_redirects=False, trust_env=False) as client:
        async def one(name, url):
            try:
                result = await client.get(f"{url.rstrip('/')}/ready")
                return name, result.status_code == 200 and result.json().get("ready") is True
            except (httpx.HTTPError, ValueError):
                return name, False
        return dict(await asyncio.gather(*(one(name, url) for name, url in urls.items())))
