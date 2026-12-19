from core.insights import make_plan, _plan_is_complete
from core.retrieval import EvidenceIndex


GOOD_PLAN = """## Measured facts
- One journal note reports improved mood after walks [E1].
## Interpretations
- Walking may be worth continuing [E1].
## Assumptions
- The user is willing to keep walking; this is a proposal, not a fact.
## Missing information
- No evidence about budget, goals, or schedule.
## Three priorities
1. Continue the walks associated with improved mood [E1].
2. Record weekly reflections to check whether the pattern continues [E1].
3. Review progress monthly before setting additional commitments [E2].
## Recommendations
- Track mood after walks for a month [E1].
## Monthly milestones
- January: begin a simple weekly note.
- February: record relevant outcomes.
- March: review progress.
- April: continue monthly notes.
- May: review trends.
- June: check completeness.
- July: adapt the plan.
- August: record outcomes.
- September: review missing data.
- October: maintain notes.
- November: prepare a summary.
- December: complete the annual review.
"""


def test_planner_prompt_includes_evidence_from_every_source(monkeypatch):
    records = [
        {"source":"journal.txt","ref":"section 1","text":"Daily walks improved my mood.","kind":"text"},
        {"source":"events.csv","ref":"row 2","text":"date: 2026-01-01; activity: walk","kind":"row","data":{}},
        {"source":"calendar.json","ref":"record 1","text":"weekly planning","kind":"row","data":{}},
        {"source":"notes.pdf","ref":"page 1","text":"project deadline stress","kind":"text"},
    ]
    captured={}
    def fake_generate(prompt,max_output_tokens):
        captured["prompt"]=prompt
        captured["limit"]=max_output_tokens
        return GOOD_PLAN,None
    monkeypatch.setattr("core.insights.gemini_generate",fake_generate)
    result=make_plan(EvidenceIndex(records,None,"lexical fallback"),{"expenses":None,"monthly":[]})
    assert result==GOOD_PLAN
    assert captured["limit"]==2200
    for source in ("Daily walks improved my mood","date: 2026-01-01","weekly planning","project deadline stress"):
        assert source in captured["prompt"]
    assert "no known currency" in captured["prompt"]


def test_planner_validator_rejects_truncated_priority():
    assert _plan_is_complete(GOOD_PLAN)
    assert not _plan_is_complete(GOOD_PLAN.replace("Review progress monthly before setting additional commitments [E2].", "Stabil"))


def test_planner_validator_requires_twelve_months():
    shortened=GOOD_PLAN.replace("- December: complete the annual review.\n", "")
    assert not _plan_is_complete(shortened)


def test_planning_retrieval_covers_sources_before_filling_records():
    records=[{"source":"journal.txt","ref":str(i),"text":"note "*30} for i in range(10)]
    records.append({"source":"calendar.pdf","ref":"page 1","text":"event evidence"})
    selected=EvidenceIndex(records,None,"lexical fallback").search_for_planning(max_records=5)
    assert {r["source"] for r,_ in selected}=={"journal.txt","calendar.pdf"}
