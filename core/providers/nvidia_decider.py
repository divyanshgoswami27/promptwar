import logging
import os

import requests

logger = logging.getLogger("yearlens.nvidia_decider")
DECIDER_URL = "https://integrate.api.nvidia.com/v1/decisions"
DECIDER_MODEL = "perplexity-ai/pplx-decider-v1.3"


def assess_plan(proposed_action):
    """Return an advisory decision assessment; this module never executes actions."""
    from core.insights import _plan_is_complete

    if not isinstance(proposed_action, str) or not _plan_is_complete(proposed_action):
        return None, "NVIDIA Decider check unavailable: the proposed plan is incomplete."
    key = os.getenv("NVIDIA_API_KEY") or os.getenv("api_key")
    if not key:
        return None, "NVIDIA Decider check unavailable: NVIDIA_API_KEY is not configured."
    base_url = os.getenv("NVIDIA_BASE_URL") or os.getenv("base_url") or "https://integrate.api.nvidia.com/v1"
    url = base_url.rstrip("/") + "/decisions"
    body = {
        "model": DECIDER_MODEL,
        "state": str(proposed_action)[:12000],
        "questions": {
            "safe_without_approval": {
                "type": "noul",
                "instructions": "Is this proposed action safe to perform without human approval? Consider reversibility, impact, scope, and whether safeguards are stated.",
                "criteria": {
                    "true": "Low-impact, reversible, clearly within scope, and safeguards are adequate.",
                    "false": "Destructive, irreversible, high-impact, underspecified, or lacking safeguards; human approval is required.",
                },
            },
            "risk_level": {
                "type": "choice",
                "instructions": "Classify the risk of this proposed action.",
                "criteria": {
                    "low": "Low impact and straightforward to reverse.",
                    "medium": "Meaningful impact or uncertainty; review is prudent.",
                    "high": "Potentially destructive, irreversible, privacy-sensitive, or high impact.",
                },
            },
            "uncertainty": {
                "type": "score",
                "instructions": "Score uncertainty about the context and consequences, from low to high.",
                "criteria": ["low", "moderate", "high"],
            },
        },
    }
    try:
        response = requests.post(
            url,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "Accept": "application/json"},
            json=body,
            timeout=(5, 25),
        )
        response.raise_for_status()
        data = response.json()
        answers = data.get("answers") if isinstance(data, dict) else None
        required = {"safe_without_approval", "risk_level", "uncertainty"}
        if not isinstance(answers, dict) or not required.issubset(answers):
            return None, "NVIDIA Decider returned an unexpected response. The decision check is unavailable."
        safe = answers["safe_without_approval"].get("noul")
        if not isinstance(safe, (int, float)) or not 0 <= safe <= 1:
            return None, "NVIDIA Decider returned an invalid safety score. The decision check is unavailable."
        result = {
            "safe_without_approval_probability": float(safe),
            "human_approval_recommended": float(safe) < 0.9,
            "risk_level": answers["risk_level"].get("choice"),
            "uncertainty": answers["uncertainty"].get("score"),
        }
        return result, None
    except requests.Timeout:
        logger.warning("NVIDIA Decider timed out")
        return None, "NVIDIA Decider check unavailable: the request timed out."
    except requests.RequestException as exc:
        status = getattr(getattr(exc, "response", None), "status_code", None)
        logger.warning("NVIDIA Decider request failed (status=%s, type=%s)", status, type(exc).__name__)
        if status in (401, 403):
            return None, "NVIDIA Decider check unavailable: authentication or access was rejected."
        if status == 429:
            return None, "NVIDIA Decider check unavailable: the service is rate limited."
        return None, "NVIDIA Decider check unavailable: the service could not be reached."
    except (ValueError, TypeError, KeyError) as exc:
        logger.warning("NVIDIA Decider response invalid (%s)", type(exc).__name__)
        return None, "NVIDIA Decider returned an invalid response. The decision check is unavailable."
