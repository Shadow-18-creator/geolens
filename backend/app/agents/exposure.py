from typing import Optional
from pydantic import BaseModel

ALPHA = {
    "supplier": 1.2,
    "region": 1.0,
    "commodity": 1.0,
    "customer": 0.9,
    "sector": 0.6,
}
DEFAULT_WEIGHT = 0.15


class ExposureResult(BaseModel):
    exposure_score: float
    direction: str
    channels: list[dict]
    rationale: str


def compute_exposure_score(
    static_exposures: list[dict],
    event_dimensions: dict[str, list[str]],
    event_severity: int,
) -> ExposureResult:
    """
    Compute exposure score using the GeoLens formula:
    ExposureScore = min(100, 100 * RawMatch * S_E / 5)
    """
    channels = []
    raw_match = 0.0

    for exposure in static_exposures:
        dim_type = exposure["dimension_type"]
        dim_value = exposure["dimension_value"]
        weight = float(exposure.get("weight", DEFAULT_WEIGHT))
        alpha = ALPHA.get(dim_type, 1.0)

        event_values = event_dimensions.get(dim_type, [])

        match_score = 0.0
        matched_value = None
        for ev_val in event_values:
            if dim_value.lower() in ev_val.lower() or ev_val.lower() in dim_value.lower():
                match_score = 1.0
                matched_value = ev_val
                break
            elif any(
                keyword in ev_val.lower() or keyword in dim_value.lower()
                for keyword in ["asia", "europe", "energy", "tech", "financial"]
            ):
                match_score = 0.5
                matched_value = ev_val

        if match_score > 0 and matched_value:
            contribution = weight * match_score * alpha
            raw_match += contribution
            channels.append(
                {
                    "type": dim_type,
                    "match": matched_value,
                    "weight": weight,
                    "contribution": round(contribution * 100, 1),
                }
            )

    score = min(100.0, 100.0 * raw_match * event_severity / 5)
    score = round(score, 2)

    direction = "uncertain"
    if score > 50:
        direction = "negative"
    elif score > 20:
        direction = "mixed"
    elif score > 0:
        direction = "uncertain"

    rationale = f"Exposure score of {score:.1f}/100 based on {len(channels)} matched dimension(s)."
    if channels:
        top = max(channels, key=lambda x: x["contribution"])
        rationale += f" Primary channel: {top['type']} → {top['match']} ({top['weight']*100:.0f}% exposure weight)."

    return ExposureResult(
        exposure_score=score,
        direction=direction,
        channels=channels,
        rationale=rationale,
    )
