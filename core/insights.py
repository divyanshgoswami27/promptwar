import json
import re

from core.providers.gemini import generate as gemini_generate


def is_provider_error(text):
    return isinstance(text, str) and text.startswith((
        "Gemini is not configured", "Gemini is rate limited", "Gemini timed out",
        "Gemini rejected", "Gemini could not", "Gemini returned", "Gemini service", "Gemini's",
        "The configured Gemini", "Plan is incomplete",
    ))


def _ask(prompt):
    answer, error = gemini_generate(prompt)
    return answer if answer is not None else error


def answer_question(question, challenge, index, analytics):
    hits = index.search(question + " " + challenge)
    evidence, citations = [], []
    for i, (record, _score) in enumerate(hits, 1):
        tag = f"E{i}"
        evidence.append(f"[{tag}] {record['source']} {record['ref']}: {record['text'][:1600]}")
        citations.append(f"[{tag}] {record['source']} — {record['ref']}")
    prompt = (
        f"Question: {question}\nChallenge: {challenge or '(none)'}\nAnalytics: {analytics}\nEvidence:\n"
        + "\n".join(evidence or ["No matching evidence found."])
    )
    answer = _ask(prompt)
    if citations and not is_provider_error(answer):
        answer += "\n\nSources: " + "; ".join(citations)
    elif not citations:
        answer += "\n\nNo matching uploaded evidence was retrieved; treat any interpretation as unsupported."
    return {"answer": answer, "citations": citations}


def make_plan(index, analytics):
    hits = index.search_for_planning()
    evidence = "\n".join(
        f"[E{i}] {record['source']} {record['ref']}: {record['text'][:1200]}"
        for i, (record, _score) in enumerate(hits, 1)
    ) or "No uploaded evidence was available."
    prompt = f"""Create a concise next-year plan from this user's records.

Rules:
- Use only the provided evidence and measured analytics. Do not invent income, currency, financial context, goals, or personal circumstances.
- Cite evidence only with the supplied [E#] identifiers. Label measured statistics separately from interpretations.
- State assumptions as tentative recommendations and state missing information explicitly.
- Give exactly three priorities, each one complete sentence with terminal punctuation and at least one evidence citation where evidence supports it. Do not cut a priority off mid-word.
- Include specific recommendations and twelve actionable monthly milestones, exactly one short sentence for each month. Keep each milestone under 20 words. If evidence is thin, say so and keep recommendations modest.
- Return all sections below with non-empty content. Do not include hidden reasoning.

## Measured facts
## Interpretations
## Assumptions
## Missing information
## Three priorities
1. Complete sentence.
2. Complete sentence.
3. Complete sentence.
## Recommendations
## Monthly milestones
- January: ...
- February: ...
- March: ...
- April: ...
- May: ...
- June: ...
- July: ...
- August: ...
- September: ...
- October: ...
- November: ...
- December: ...

Measured analytics (amounts have no known currency unless explicitly present in source data):
{json.dumps(analytics,ensure_ascii=False,default=str)}

Uploaded evidence, selected across every source file:
{evidence}
"""
    answer,error=gemini_generate(prompt,max_output_tokens=2200)
    if error:return error
    if not _plan_is_complete(answer):
        return "Plan is incomplete or truncated; no recommendations were saved. Please retry with fewer or shorter source files."
    return answer


def _plan_is_complete(text):
    matches=list(re.finditer(r"(?im)^#{1,3}\s*(.*?)\s*$",text))
    sections={}
    for i,match in enumerate(matches):
        title=match.group(1).strip().lower()
        end=matches[i+1].start() if i+1<len(matches) else len(text)
        sections[title]=text[match.end():end].strip()
    required=("measured facts","interpretations","assumptions","missing information","recommendations","monthly milestones")
    if any(not sections.get(title) for title in required):return False
    priority_body=sections.get("three priorities")
    if not priority_body:return False
    lines=[line.strip() for line in priority_body.splitlines() if line.strip()]
    priorities=[]
    for line in lines:
        m=re.match(r"^(?:[-*]\s*)?(?:\*\*)?([1-3])[.)](?:\*\*)?\s+(.+)$",line)
        if m:priorities.append(m.group(2).strip().rstrip("*"))
    if len(priorities)!=3 or not all(re.search(r"[.!?][\"'’”)]*$",item) for item in priorities):
        return False
    month_names=("january","february","march","april","may","june","july","august","september","october","november","december")
    milestones=sections["monthly milestones"].splitlines()
    seen=set()
    for line in milestones:
        cleaned=line.strip().lower().lstrip("-* ").strip("*")
        match=re.match(r"(?:month\s+)?(\d{1,2})(?:\s*\([^)]*\))?\s*[:.)]",cleaned)
        if match and 1<=int(match.group(1))<=12:
            seen.add(int(match.group(1)))
            continue
        for month_number,month_name in enumerate(month_names,1):
            if re.match(rf"{month_name}\s*[:.)]",cleaned):
                seen.add(month_number)
                break
    return len(seen)==12
