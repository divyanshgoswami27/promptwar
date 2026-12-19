from unittest.mock import Mock

from core.providers import nvidia_decider

VALID_PLAN = """## Measured facts
Synthetic fact [E1].
## Interpretations
Synthetic interpretation [E1].
## Assumptions
No additional assumptions.
## Missing information
Synthetic details are absent.
## Three priorities
1. Keep the reversible synthetic change [E1].
2. Review the result next month [E1].
3. Record whether the change helped [E1].
## Recommendations
Use a reversible draft only.
## Monthly milestones
January: check the draft.
February: review the draft.
March: record outcomes.
April: adjust the routine.
May: review progress.
June: check completeness.
July: record feedback.
August: update the notes.
September: review evidence.
October: continue tracking.
November: prepare a summary.
December: review the year.
"""


def _success_response():
    response = Mock()
    response.json.return_value = {
        "answers": {
            "safe_without_approval": {"type": "noul", "noul": 0.15},
            "risk_level": {"type": "choice", "choice": "high"},
            "uncertainty": {"type": "score", "score": 2},
        }
    }
    return response


def test_decider_uses_typed_request_and_requires_human_review(monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "test-key")
    post = Mock(return_value=_success_response())
    monkeypatch.setattr(nvidia_decider.requests, "post", post)
    result, error = nvidia_decider.assess_plan(VALID_PLAN)
    assert error is None
    assert result["human_approval_recommended"] is True
    request = post.call_args.kwargs["json"]
    assert request["model"] == "perplexity-ai/pplx-decider-v1.3"
    assert request["questions"]["safe_without_approval"]["type"] == "noul"
    assert post.call_args.kwargs["timeout"] == (5, 25)


def test_decider_missing_key_is_unavailable(monkeypatch):
    monkeypatch.delenv("NVIDIA_API_KEY", raising=False)
    monkeypatch.delenv("api_key", raising=False)
    result, error = nvidia_decider.assess_plan(VALID_PLAN)
    assert result is None and "unavailable" in error


def test_decider_timeout_never_claims_approval(monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "test-key")
    monkeypatch.setattr(nvidia_decider.requests, "post", Mock(side_effect=nvidia_decider.requests.Timeout))
    result, error = nvidia_decider.assess_plan(VALID_PLAN)
    assert result is None and "timed out" in error


def test_decider_rejects_malformed_response(monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "test-key")
    response = Mock()
    response.json.return_value = {"unexpected": True}
    monkeypatch.setattr(nvidia_decider.requests, "post", Mock(return_value=response))
    result, error = nvidia_decider.assess_plan(VALID_PLAN)
    assert result is None and "unavailable" in error


def test_incomplete_plan_is_never_submitted(monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "test-key")
    post=Mock()
    monkeypatch.setattr(nvidia_decider.requests,"post",post)
    result,error=nvidia_decider.assess_plan("Priority 1: Stabil...")
    assert result is None and "incomplete" in error
    post.assert_not_called()


def test_decider_auth_failure_is_safe(monkeypatch):
    monkeypatch.setenv("NVIDIA_API_KEY", "test-key")
    response = Mock(status_code=403)
    error = nvidia_decider.requests.HTTPError(response=response)
    monkeypatch.setattr(nvidia_decider.requests, "post", Mock(side_effect=error))
    result, message = nvidia_decider.assess_plan(VALID_PLAN)
    assert result is None and "authentication" in message
