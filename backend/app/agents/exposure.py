"""Score how strongly a world event touches a company."""
from pydantic import BaseModel

# Importance multipliers by link type (supplier risks matter more than broad sector overlap)
LINK_MULTIPLIERS = {
    "supplier": 1.2,
    "region": 1.0,
    "commodity": 1.0,
    "customer": 0.9,
    "sector": 0.6,
}
DEFAULT_WEIGHT = 0.15
BROAD_KEYWORDS = ("asia", "europe", "energy", "tech", "financial")


class ExposureResult(BaseModel):
    exposure_score: float
    direction: str
    channels: list[dict]
    rationale: str


def _match_strength(company_value: str, event_values: list[str]) -> tuple[float, str | None]:
    """Return (match_strength, matched_label): 1.0 for direct match, 0.5 for shared broad label."""
    comp_lower = company_value.lower()
    for ev_val in event_values:
        ev_lower = ev_val.lower()
        if comp_lower in ev_lower or ev_lower in comp_lower:
            return 1.0, ev_val
        if any(word in ev_lower and word in comp_lower for word in BROAD_KEYWORDS):
            return 0.5, ev_val
    return 0.0, None


def compute_exposure_score(
    static_exposures: list[dict],
    event_dimensions: dict[str, list[str]],
    event_severity: int,
) -> ExposureResult:
    """
    Score exposure from 0 to 100 based on overlapping regions, suppliers,
    commodities, customers, and sectors scaled by event severity (1-5).
    """
    channels = []
    raw_total = 0.0

    for item in static_exposures:
        link_type = item["dimension_type"]
        company_val = item["dimension_value"]
        weight = float(item.get("weight", DEFAULT_WEIGHT))
        multiplier = LINK_MULTIPLIERS.get(link_type, 1.0)

        strength, matched = _match_strength(company_val, event_dimensions.get(link_type, []))
        if strength > 0 and matched:
            contribution = weight * strength * multiplier
            raw_total += contribution
            channels.append(
                {
                    "type": link_type,
                    "match": matched,
                    "weight": weight,
                    "contribution": round(contribution * 100, 1),
                }
            )

    score = round(min(100.0, 100.0 * raw_total * event_severity / 5), 2)

    if score > 50:
        direction = "negative"
    elif score > 20:
        direction = "mixed"
    else:
        direction = "uncertain"

    rationale = f"Exposure score of {score:.1f}/100 from {len(channels)} matched link(s)."
    if channels:
        top = max(channels, key=lambda c: c["contribution"])
        rationale += f" Main link: {top['type']} ({top['match']}, {top['weight'] * 100:.0f}% weight)."

    return ExposureResult(
        exposure_score=score,
        direction=direction,
        channels=channels,
        rationale=rationale,
    )
