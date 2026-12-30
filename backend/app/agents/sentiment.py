"""FinBERT sentiment analyzer for GeoLens (ProsusAI/finbert).

Supports three modes automatically:
1. Custom Colab/Kaggle tunnel URL via FINBERT_API_URL
2. Hugging Face Inference API via HF_API_TOKEN
3. Lightweight deterministic financial-lexicon fallback (zero external deps)
"""
import logging
from typing import Literal
import httpx
from pydantic import BaseModel
from app.config import settings

logger = logging.getLogger(__name__)

HF_FINBERT_URL = "https://router.huggingface.co/hf-inference/models/ProsusAI/finbert"

NEGATIVE_TERMS = {
    "disruption", "disruptions", "sanctions", "tariff", "tariffs", "delay", "delays",
    "shortage", "decline", "drop", "risk", "reroute", "rerouting", "restrict",
    "restricted", "loss", "down", "downgrade", "cut", "cuts", "war", "conflict",
    "volatility", "inflation", "penalty", "surcharge", "surcharges", "bottleneck",
}
POSITIVE_TERMS = {
    "growth", "expand", "expansion", "subsidy", "incentive", "incentives", "surge",
    "profit", "beat", "upgrade", "record", "gain", "gains", "bullish", "strong",
    "recovery", "approval", "approved", "fast-track", "boost", "rise", "resilience",
}


class SentimentResult(BaseModel):
    label: Literal["positive", "negative", "neutral"]
    direction: Literal["positive", "negative", "mixed", "uncertain"]
    confidence: float
    scores: dict[str, float]
    source: str


def _label_to_direction(label: str, confidence: float) -> str:
    if confidence < 0.50:
        return "uncertain"
    if label == "neutral":
        return "mixed" if confidence < 0.70 else "uncertain"
    return label


def _lexicon_fallback(text: str) -> SentimentResult:
    words = {w.strip(".,;:!?()[]\"'").lower() for w in text.split()}
    pos = len(words & POSITIVE_TERMS)
    neg = len(words & NEGATIVE_TERMS)
    total = pos + neg

    if total == 0:
        scores = {"positive": 0.20, "negative": 0.20, "neutral": 0.60}
        label = "neutral"
    else:
        pos_s = round(0.10 + 0.80 * (pos / total), 3)
        neg_s = round(0.10 + 0.80 * (neg / total), 3)
        neu_s = round(max(0.0, 1.0 - pos_s - neg_s), 3)
        scores = {"positive": pos_s, "negative": neg_s, "neutral": neu_s}
        label = "positive" if pos > neg else ("negative" if neg > pos else "neutral")

    conf = float(scores[label])
    return SentimentResult(
        label=label,
        direction=_label_to_direction(label, conf),
        confidence=conf,
        scores=scores,
        source="lexicon-fallback",
    )


async def analyze_sentiment(text: str) -> SentimentResult:
    """Analyze financial text sentiment using FinBERT (or fallback)."""
    text = text.strip()[:2000]
    if not text:
        return SentimentResult(
            label="neutral",
            direction="uncertain",
            confidence=0.0,
            scores={"positive": 0.0, "negative": 0.0, "neutral": 1.0},
            source="empty",
        )

    # 1. Custom Colab / Kaggle FinBERT endpoint
    if settings.FINBERT_API_URL:
        try:
            async with httpx.AsyncClient(timeout=20) as client:
                url = settings.FINBERT_API_URL.rstrip("/") + "/sentiment"
                resp = await client.post(url, json={"text": text})
                resp.raise_for_status()
                data = resp.json()
                scores = data.get("scores", {})
                label = data.get("label") or max(scores, key=scores.get)
                conf = float(data.get("confidence", scores.get(label, 0.0)))
                return SentimentResult(
                    label=label,
                    direction=_label_to_direction(label, conf),
                    confidence=round(conf, 4),
                    scores={k: round(float(v), 4) for k, v in scores.items()},
                    source="finbert-custom",
                )
        except Exception as e:
            logger.warning(f"Custom FinBERT endpoint failed, falling back: {e}")

    # 2. Hugging Face Inference API (ProsusAI/finbert)
    if settings.HF_API_TOKEN:
        try:
            headers = {"Authorization": f"Bearer {settings.HF_API_TOKEN}"}
            async with httpx.AsyncClient(timeout=20) as client:
                resp = await client.post(HF_FINBERT_URL, headers=headers, json={"inputs": text})
                resp.raise_for_status()
                raw = resp.json()
                items = raw[0] if isinstance(raw, list) and raw and isinstance(raw[0], list) else raw
                scores = {item["label"].lower(): float(item["score"]) for item in items}
                label = max(scores, key=scores.get)
                conf = scores[label]
                return SentimentResult(
                    label=label,
                    direction=_label_to_direction(label, conf),
                    confidence=round(conf, 4),
                    scores={k: round(v, 4) for k, v in scores.items()},
                    source="finbert-hf",
                )
        except Exception as e:
            logger.warning(f"HF FinBERT API failed, falling back: {e}")

    # 3. Deterministic local fallback
    return _lexicon_fallback(text)
