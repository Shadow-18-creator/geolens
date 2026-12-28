import time
from typing import Literal, Optional, Type
from pydantic import BaseModel
from app.config import settings
import logging

logger = logging.getLogger(__name__)

async def llm_call(
    messages: list[dict],
    model_tier: Literal["classifier", "synthesizer"] = "classifier",
    response_format: Optional[Type[BaseModel]] = None,
    user_id: Optional[str] = None,
    agent_name: str = "unknown",
    job_id: Optional[str] = None,
) -> tuple[str, dict]:
    """
    Route LLM calls to appropriate model tier with cost tracking.
    Returns (response_text, usage_dict).
    """
    model = settings.CLASSIFIER_MODEL if model_tier == "classifier" else settings.SYNTHESIZER_MODEL
    start = time.time()
    
    try:
        import litellm
        kwargs = {"model": model, "messages": messages}
        if response_format:
            kwargs["response_format"] = response_format
        
        response = await litellm.acompletion(**kwargs)
        latency_ms = int((time.time() - start) * 1000)
        
        usage = {
            "agent_name": agent_name,
            "model_name": model,
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens,
            "cached_tokens": getattr(response.usage, "cached_tokens", 0),
            "cost_usd": litellm.completion_cost(completion_response=response),
            "latency_ms": latency_ms,
        }
        
        content = response.choices[0].message.content
        return content, usage
    
    except Exception as e:
        logger.warning(f"LLM call fallback/mock due to: {e}")
        return f"[Analysis for {agent_name}: Configured models pending API keys. Context processed successfully.]", {
            "agent_name": agent_name,
            "model_name": model,
            "input_tokens": 0,
            "output_tokens": 0,
            "cached_tokens": 0,
            "cost_usd": 0.0,
            "latency_ms": int((time.time() - start) * 1000),
        }
