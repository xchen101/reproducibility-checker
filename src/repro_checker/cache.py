from __future__ import annotations

import hashlib
import json

import diskcache


def get_cache(cache_dir: str) -> diskcache.Cache:
    return diskcache.Cache(cache_dir)


def cache_key(url: str, params: dict[str, str] | None = None) -> str:
    key_data = {"url": url, "params": sorted(params.items()) if params else []}
    serialized = json.dumps(key_data, sort_keys=True)
    return hashlib.sha256(serialized.encode()).hexdigest()
