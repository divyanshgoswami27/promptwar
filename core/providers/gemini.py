import logging
import os
import time

from google import genai
from google.genai import types

logger = logging.getLogger("yearlens.gemini")
SYSTEM_PROMPT = (
    "You are YearLens, an honest annual-review analyst. Use only provided evidence and analytics. "
    "Separate measured facts from interpretation. Cite evidence labels like [E1]. "
    "State uncertainty and missing information. Never invent statistics. "
    "Do not reveal hidden reasoning; provide only concise answers and conclusions."
)


def _discover_generation_model(client, excluded):
    models = client.models.list(config={"page_size": 100})
    candidates = []
    for model in models:
        name = (getattr(model, "name", "") or "").removeprefix("models/")
        actions = getattr(model, "supported_actions", None) or []
        if name not in excluded and "generateContent" in actions:
            candidates.append(name)
    # Prefer this account-verified model when it is still advertised; otherwise
    # prefer Gemini family models over Gemma and other task-specific models.
    if "gemini-helium" in candidates:
        return "gemini-helium"
    return next((name for name in candidates if name.startswith("gemini-")), candidates[0] if candidates else None)


def _generate_with_retry(client, model, prompt, config):
    for attempt in range(2):
        try:
            return client.models.generate_content(model=model, contents=prompt, config=config)
        except Exception as exc:
            status = getattr(exc, "code", None) or getattr(exc, "status_code", None)
            if attempt == 0 and status in (500, 502, 503, 504):
                logger.warning("Gemini returned HTTP %s; retrying once", status)
                time.sleep(0.7)
                continue
            raise


def generate(prompt, max_output_tokens=1600):
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        return None, "Gemini is not configured: set GEMINI_API_KEY."
    configured_model = os.getenv("GEMINI_MODEL", "").strip()
    if not configured_model:
        return None, "Gemini is not configured: set GEMINI_MODEL to a model available to this API account."
    try:
        client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=60000))
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.2,
            max_output_tokens=max_output_tokens,
            thinking_config=types.ThinkingConfig(thinking_level="low"),
        )
        logger.info("Gemini generation request using configured model %s", configured_model)
        try:
            response = _generate_with_retry(client, configured_model, prompt, config)
        except Exception as exc:
            if getattr(exc, "code", None) != 404:
                raise
            fallback = _discover_generation_model(client, {configured_model})
            if not fallback:
                return None, "The configured Gemini model is unavailable, and no compatible model was listed."
            logger.info("Using API-listed Gemini model %s after configured model was unavailable", fallback)
            response = _generate_with_retry(client, fallback, prompt, config)
        content = getattr(response, "text", None)
        if not isinstance(content, str) or not content.strip():
            return None, "Gemini returned an empty or unexpected response. Please try again."
        candidates=getattr(response,"candidates",None) or []
        if candidates:
            finish=getattr(candidates[0],"finish_reason",None)
            reason=getattr(finish,"name",str(finish)).upper()
            if "MAX_TOKENS" in reason or "LENGTH" in reason:
                return None,"Gemini's response was truncated. Please retry with a smaller evidence set."
        return content.strip(), None
    except Exception as exc:
        status = getattr(exc, "code", None) or getattr(exc, "status_code", None)
        logger.warning("Gemini request failed (status=%s, type=%s)", status, type(exc).__name__)
        if status == 429:
            return None, "Gemini is rate limited. Please wait and try again."
        if status in (408, 504) or type(exc).__name__ in ("APITimeoutError", "TimeoutError", "RemoteProtocolError"):
            return None, f"Gemini service timed out (HTTP {status or 'timeout'}). The response was not generated; please retry."
        if status in (401, 403):
            return None, "Gemini rejected the configured API key or access. Check local settings."
        if status == 404:
            return None, "The configured Gemini model is unavailable to this API account."
        if status in (500, 502, 503):
            return None, f"Gemini service is temporarily unavailable (HTTP {status}). Please retry shortly."
        if status == 400:
            return None, "Gemini rejected this request (HTTP 400). Check the selected model and generation settings."
        if type(exc).__name__ in ("ClientError", "ServerError"):
            return None, "Gemini rejected the request or is temporarily unavailable. Check the model and try again."
        return None, "Gemini could not complete the request. Check network connectivity and try again."
