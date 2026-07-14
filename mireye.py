from typing import Any

import httpx

from app.config import get_settings


class MireyeError(Exception):
    """A safe error that can be shown to the application user."""


REQUESTED_FIELDS = [
    "elevation",
    "slope_degrees",
    "within_floodplain_polygon",
    "fema_flood_zone",
    "wildfire_annual_frequency",
    "primary_building_height_m",
    "primary_building_num_floors",
    "primary_building_footprint_sqm",
    "nearest_road_distance_m",
    "roads_within_500m_count",
    "nearest_substation_distance_m",
    "nearest_substation_max_voltage_kv",
    "lcms_class",
    "surface_water_permanence_pct",
]


async def fetch_site_data(latitude: float, longitude: float) -> dict[str, Any]:
    settings = get_settings()
    if not settings.mireye_api_token:
        raise MireyeError(
            "Mireye is not configured. Add MIREYE_API_TOKEN to a local .env file, then retry."
        )

    url = f"{settings.mireye_api_base_url.rstrip('/')}/v1/fetch"
    headers = {"Authorization": f"Bearer {settings.mireye_api_token}"}
    payload = {"lat": latitude, "lng": longitude, "fields": REQUESTED_FIELDS}
    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
            response = await client.post(url, headers=headers, json=payload)
    except httpx.TimeoutException as exc:
        raise MireyeError(
            "Mireye took longer than 60 seconds to respond. Please try again; no analysis was created."
        ) from exc
    except httpx.HTTPError as exc:
        raise MireyeError("Could not reach Mireye. Check the network and API base URL.") from exc

    if response.status_code in {401, 403}:
        raise MireyeError("Mireye rejected the API token. Check MIREYE_API_TOKEN and try again.")
    if response.is_error:
        raise MireyeError(f"Mireye returned HTTP {response.status_code}: {response.text[:250]}")
    try:
        data = response.json()
    except ValueError as exc:
        raise MireyeError("Mireye returned a response that was not valid JSON.") from exc
    if not isinstance(data, dict):
        raise MireyeError("Mireye returned an unexpected response shape.")
    return data
