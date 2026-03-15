from __future__ import annotations

import hashlib
import json
from typing import Any

import httpx

from repro_checker.cache import cache_key, get_cache
from repro_checker.config import Settings, get_settings

_USER_AGENT_TEMPLATE = "repro-checker/0.1 (mailto:{mailto})"


def get_client(settings: Settings) -> httpx.AsyncClient:
    mailto = settings.mailto_email
    return httpx.AsyncClient(
        timeout=settings.request_timeout,
        headers={
            "User-Agent": _USER_AGENT_TEMPLATE.format(mailto=mailto),
            "Accept": "application/json",
        },
        follow_redirects=True,
    )


async def cached_get(
    url: str,
    params: dict[str, str] | None = None,
    headers: dict[str, str] | None = None,
    settings: Settings | None = None,
) -> dict[str, Any]:
    if settings is None:
        settings = get_settings()

    key = cache_key(url, params)
    cache = get_cache(settings.cache_dir)

    cached_val: object = cache.get(key)
    if cached_val is not None:
        return cached_val  # type: ignore[return-value]

    async with get_client(settings) as client:
        response = await client.get(url, params=params, headers=headers)
        response.raise_for_status()
        data: dict[str, Any] = response.json()

    cache.set(key, data, expire=settings.cache_ttl_seconds)
    return data


async def post_json(
    url: str,
    json_body: dict[str, Any],
    settings: Settings | None = None,
) -> dict[str, Any]:
    if settings is None:
        settings = get_settings()

    body_serialized = json.dumps({"url": url, "body": json_body}, sort_keys=True)
    key = hashlib.sha256(body_serialized.encode()).hexdigest()

    cache = get_cache(settings.cache_dir)
    cached_val: object = cache.get(key)
    if cached_val is not None:
        return cached_val  # type: ignore[return-value]

    async with get_client(settings) as client:
        response = await client.post(url, json=json_body)
        response.raise_for_status()
        data: dict[str, Any] = response.json()

    cache.set(key, data, expire=settings.cache_ttl_seconds)
    return data
