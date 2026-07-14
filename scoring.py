from typing import Any

from app.schemas import AnalysisResponse, Evidence


def _field(data: dict[str, Any], name: str) -> Any:
    """Accept either a top-level field map or the common nested `fields` map."""
    fields = data.get("fields", data)
    return fields.get(name) if isinstance(fields, dict) else None


def _value(item: Any) -> Any:
    return item.get("value") if isinstance(item, dict) and "value" in item else item


def _number(item: Any) -> float | None:
    value = _value(item)
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _bool(item: Any) -> bool | None:
    value = _value(item)
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        if value.lower() in {"true", "yes", "1"}:
            return True
        if value.lower() in {"false", "no", "0"}:
            return False
    return None


def _evidence(label: str, item: Any) -> Evidence | None:
    if item is None:
        return None
    if isinstance(item, dict):
        return Evidence(
            label=label,
            value=str(item.get("value", "Not reported")),
            source=item.get("source") or item.get("source_name"),
            source_url=item.get("source_url") or item.get("url"),
            confidence=item.get("confidence"),
        )
    return Evidence(label=label, value=str(item))


def score_site(site_name: str, raw: dict[str, Any]) -> AnalysisResponse:
    """Transparent preliminary screen - it is not a safety certification."""
    score = 50
    strengths: list[str] = []
    cautions: list[str] = []
    evidence: list[Evidence] = []

    slope = _number(_field(raw, "slope_degrees"))
    flood_zone = _value(_field(raw, "fema_flood_zone"))
    within_floodplain = _bool(_field(raw, "within_floodplain_polygon"))
    wildfire_frequency = _number(_field(raw, "wildfire_annual_frequency"))
    road = _number(_field(raw, "nearest_road_distance_m"))
    substation = _number(_field(raw, "nearest_substation_distance_m"))
    building_size = _number(_field(raw, "primary_building_footprint_sqm"))

    if slope is not None:
        if slope <= 5:
            score += 12; strengths.append("Relatively flat terrain supports accessible operations.")
        elif slope <= 12:
            score += 4
        else:
            score -= 12; cautions.append("Steeper terrain may complicate accessibility and evacuation.")
    if within_floodplain is False:
        score += 15; strengths.append("The point is outside the reported FEMA Special Flood Hazard Area.")
    elif within_floodplain is True:
        score -= 18; cautions.append("The point is in a reported FEMA Special Flood Hazard Area; validate emergency operations constraints.")
    elif flood_zone is not None:
        flood_text = str(flood_zone).upper()
        if flood_text in {"X", "C", "NONE", "0"}:
            score += 15; strengths.append("The reported flood designation indicates lower flood exposure.")
        else:
            score -= 18; cautions.append(f"Reported flood zone {flood_zone}; verify emergency operations constraints.")
    if wildfire_frequency is not None:
        if wildfire_frequency <= 0.01:
            score += 6; strengths.append("Reported annual wildfire frequency is low.")
        elif wildfire_frequency >= 0.1:
            score -= 8; cautions.append("Reported annual wildfire frequency is elevated; plan smoke and evacuation contingencies.")
    if road is not None:
        if road <= 500:
            score += 10; strengths.append("Road access is close enough to support arrivals and supply deliveries.")
        else:
            score -= 5; cautions.append("Road access appears relatively distant; validate the access route.")
    if substation is not None:
        if substation <= 1000:
            score += 8; strengths.append("Nearby electrical infrastructure supports resilience planning.")
        else:
            cautions.append("Electrical infrastructure appears distant; confirm backup-power feasibility.")
    if building_size is not None and building_size > 0:
        score += 5; strengths.append("A built-environment signal was returned for the location.")
    else:
        cautions.append("No primary-building signal was returned; verify indoor shelter capacity on site.")

    labels = {
        "slope_degrees": "Terrain slope",
        "within_floodplain_polygon": "Within FEMA floodplain",
        "fema_flood_zone": "FEMA flood zone",
        "wildfire_annual_frequency": "Annual wildfire frequency",
        "nearest_road_distance_m": "Nearest road distance",
        "nearest_substation_distance_m": "Substation distance",
        "nearest_substation_max_voltage_kv": "Substation voltage",
        "primary_building_height_m": "Primary-building height",
        "primary_building_num_floors": "Primary-building floors",
        "primary_building_footprint_sqm": "Primary-building footprint",
        "surface_water_permanence_pct": "Surface-water permanence",
        "lcms_class": "Land-cover class",
    }
    for key, label in labels.items():
        item = _field(raw, key)
        item_evidence = _evidence(label, item)
        if item_evidence:
            evidence.append(item_evidence)

    score = max(0, min(100, score))
    verdict = "Strong candidate" if score >= 75 else "Conditional candidate" if score >= 50 else "Needs further review"
    summary = (
        f"{site_name} is a {verdict.lower()} for a climate-resilience hub based on the available "
        "Mireye environmental and infrastructure signals. This is a screening result, not an emergency-siting approval."
    )
    return AnalysisResponse(site_name=site_name, score=score, verdict=verdict, summary=summary,
                            strengths=strengths or ["No positive screening signals were available."],
                            cautions=cautions or ["No major caution was identified by the available fields."],
                            evidence=evidence, raw_fields=raw)
