from core.insights import answer_question, make_plan


VALID_PLAN = """## Measured facts
There was one observed habit [E1].
## Interpretations
The habit may be helpful [E1].
## Assumptions
It is reasonable to continue cautiously.
## Missing information
Frequency is unknown.
## Three priorities
1. Continue the observed habit and track it [E1].
2. Review the routine after one month [E1].
3. Adjust the routine based on recorded outcomes [E1].
## Recommendations
Track the habit weekly [E1].
## Monthly milestones
January: Record the routine [E1].
February: Review stress [E1].
March: Review records [E1].
April: Add a note [E1].
May: Review mood [E1].
June: Check the log [E1].
July: Adjust the routine [E1].
August: Record learning [E1].
September: Review evidence [E1].
October: Keep recording [E1].
November: Prepare a review [E1].
December: Summarize the year [E1].
"""


class FakeIndex:
    def search(self, query):
        return [({"source": "journal.txt", "ref": "section 1", "text": "Walks improved mood."}, 1.0)]

    def search_for_planning(self):
        return [({"source": "journal.txt", "ref": "section 1", "text": "Walks improved mood."}, 1.0)]


def test_question_answering_routes_to_gemini(monkeypatch):
    calls = []

    def fake_gemini(prompt, max_output_tokens=1600):
        calls.append((prompt, max_output_tokens))
        return "The journal says walks improved mood [E1].", None

    monkeypatch.setattr("core.insights.gemini_generate", fake_gemini)
    result = answer_question("What improved my mood?", "", FakeIndex(), {})
    assert len(calls) == 1
    assert "Walks improved mood" in calls[0][0]
    assert "[E1]" in result["answer"]
    assert result["citations"] == ["[E1] journal.txt — section 1"]


def test_planning_routes_to_gemini_and_preserves_evidence(monkeypatch):
    calls = []

    def fake_gemini(prompt, max_output_tokens=1600):
        calls.append((prompt, max_output_tokens))
        return VALID_PLAN, None

    monkeypatch.setattr("core.insights.gemini_generate", fake_gemini)
    result = make_plan(FakeIndex(), {"monthly": []})
    assert result == VALID_PLAN
    assert len(calls) == 1
    assert calls[0][1] == 2200
    assert "Walks improved mood" in calls[0][0]
    assert "[E1]" in calls[0][0]
