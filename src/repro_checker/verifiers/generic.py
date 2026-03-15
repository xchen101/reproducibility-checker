"""Generic HTTP verifier: checks accessibility of linked resources via HEAD/GET."""

from __future__ import annotations

import asyncio
import re
from datetime import UTC, datetime

import httpx

from repro_checker.config import get_settings
from repro_checker.models.resources import (
    AccessibilityResult,
    IdentifierType,
    LinkedResource,
    ResourceType,
)

_SEMAPHORE_LIMIT = 10


def _resolve_url(resource: LinkedResource) -> str | None:
    """Return the URL to probe, or None if the resource is not resolvable."""
    if resource.identifier_type == IdentifierType.doi:
        doi = resource.identifier
        # Strip any existing doi.org prefix to avoid double-prefixing
        doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi)
        return f"https://doi.org/{doi}"
    if resource.identifier_type == IdentifierType.url:
        return resource.identifier
    # ark / handle / urn — not handled by the generic verifier
    return None


async def _check_one(
    resource: LinkedResource,
    semaphore: asyncio.Semaphore,
    timeout: float,
) -> AccessibilityResult:
    """Probe a single resource URL and return an AccessibilityResult."""
    url = _resolve_url(resource)
    if url is None:
        return AccessibilityResult(
            resource=resource,
            checked_at=datetime.now(tz=UTC),
            http_status=None,
            is_accessible=False,
            error="Identifier type not supported by generic verifier",
        )

    async with semaphore:
        try:
            async with httpx.AsyncClient(
                timeout=timeout,
                follow_redirects=True,
            ) as client:
                # Try HEAD first
                try:
                    response = await client.head(url)
                    if response.status_code == 405:
                        # Server does not allow HEAD; fall back to GET
                        response = await client.get(url)
                except httpx.HTTPStatusError:
                    # Re-raise; handled in outer except
                    raise

            status = response.status_code
            return AccessibilityResult(
                resource=resource,
                checked_at=datetime.now(tz=UTC),
                http_status=status,
                is_accessible=status < 400,
                requires_auth=status in (401, 403),
            )

        except httpx.TimeoutException as exc:
            return AccessibilityResult(
                resource=resource,
                checked_at=datetime.now(tz=UTC),
                http_status=None,
                is_accessible=False,
                error=f"Request timed out: {exc}",
            )
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            return AccessibilityResult(
                resource=resource,
                checked_at=datetime.now(tz=UTC),
                http_status=status,
                is_accessible=False,
                requires_auth=status in (401, 403),
                error=str(exc),
            )
        except Exception as exc:  # noqa: BLE001
            return AccessibilityResult(
                resource=resource,
                checked_at=datetime.now(tz=UTC),
                http_status=None,
                is_accessible=False,
                error=str(exc),
            )


async def verify_resources(resources: list[LinkedResource]) -> list[AccessibilityResult]:
    """Check accessibility of all non-article resources with resolvable identifiers.

    Uses a semaphore of 10 to cap concurrent HTTP connections. Each resource is
    probed with HTTP HEAD; a 405 response triggers a GET fallback. Results are
    returned in the same order as the input list (articles are skipped entirely).
    """
    settings = get_settings()
    timeout = settings.request_timeout

    # Filter: skip articles; keep only DOIs and URLs
    resolvable = [
        r for r in resources
        if r.resource_type != ResourceType.article
        and r.identifier_type in (IdentifierType.doi, IdentifierType.url)
    ]

    if not resolvable:
        return []

    semaphore = asyncio.Semaphore(_SEMAPHORE_LIMIT)
    tasks = [_check_one(r, semaphore, timeout) for r in resolvable]
    results: list[AccessibilityResult] = await asyncio.gather(*tasks)
    return results
