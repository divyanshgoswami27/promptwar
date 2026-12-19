import os
import logging
from google import genai
from google.genai import types
from openai import OpenAI
from openai import APIConnectionError, APITimeoutError, APIStatusError, RateLimitError
SYSTEM_PROMPT = ("You are YearLens, an honest annual-review analyst. Use only provided evidence and analytics. "
                "Separate measured facts from interpretation. Cite evidence labels like [E1]. "
                "State uncertainty and missing information. Never invent statistics. "
                "Do not reveal hidden reasoning; provide only a concise answer and conclusions.")
logger=logging.getLogger("yearlens.ai")

def _nvidia_settings():
    key=os.getenv("NVIDIA_API_KEY") or os.getenv("api_key")
    base_url=os.getenv("NVIDIA_BASE_URL") or os.getenv("base_url") or "https://integrate.api.nvidia.com/v1"
    model=os.getenv("NVIDIA_MODEL") or os.getenv("nvidia_model") or "nvidia/nemotron-3-ultra-550b-a55b"
    return key,base_url,model

def _ask(prompt):
    provider=os.getenv("YEARLENS_PROVIDER", "gemini").strip().lower()
    if provider not in ("gemini", "nvidia"):
        return "Unknown AI provider. Set YEARLENS_PROVIDER to gemini or nvidia."
    try:
        if provider == "gemini":
            key=os.getenv("GEMINI_API_KEY")
            if not key:return "AI answers require GEMINI_API_KEY. Configure it in your local .env file. The evidence is available for review."
            client=genai.Client(api_key=key, http_options=types.HttpOptions(timeout=60000))
            response=client.models.generate_content(
                model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"), contents=prompt,
                config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT, temperature=0.2, max_output_tokens=1600))
            content=response.text
        else:
            key,base_url,model=_nvidia_settings()
            if not key:return "AI answers require NVIDIA_API_KEY. Configure it in your local .env file. The evidence is available for review."
            client=OpenAI(base_url=base_url,api_key=key,timeout=60.0,max_retries=2)
            response=client.chat.completions.create(model=model,
                messages=[{"role":"system","content":SYSTEM_PROMPT},{"role":"user","content":prompt}],temperature=0.2,max_tokens=1600)
            if not getattr(response,"choices",None): return "The NVIDIA AI service returned an empty response. Please try again."
            content=response.choices[0].message.content
        if not isinstance(content,str): return "The AI provider returned an unexpected response. Please try again."
        return content.strip() if content else "The AI provider returned an empty answer. Please try again."
    except Exception as exc:
        logger.warning("YearLens %s provider error (%s)",provider,type(exc).__name__)
        status=getattr(exc,"status_code",None) or getattr(exc,"code",None)
        if isinstance(exc,RateLimitError) or status==429: return f"The {provider.title()} AI service is rate limited. Please wait and try again."
        if isinstance(exc,(APITimeoutError,APIConnectionError)) or status in (408,503,504): return f"The {provider.title()} AI service could not be reached in time. Check your connection and try again."
        if isinstance(exc,APIStatusError) and status in (400,401,403): return f"{provider.title()} rejected the configured API key, model, or request. Check your local settings."
        if isinstance(exc,APIStatusError) and status==404: return f"The configured {provider.title()} model is unavailable. Check the model setting."
        if provider=="gemini" and type(exc).__name__ in ("ClientError","ServerError"):
            status=getattr(exc,"code",None)
            if status==429:return "Gemini is rate limited. Please wait and try again."
            if status in (400,401,403):return "Gemini rejected the configured API key, model, or request. Check local settings."
            if status==404:return "The configured Gemini model is unavailable. Check GEMINI_MODEL."
        return f"The {provider.title()} AI request failed. Check your setup and try again."

def answer_question(question,challenge,index,analytics):
    hits=index.search(question+" "+challenge)
    evidence=[]; citations=[]
    for i,(r,score) in enumerate(hits,1):
        tag=f"E{i}"; evidence.append(f"[{tag}] {r['source']} {r['ref']}: {r['text'][:1600]}"); citations.append(f"[{tag}] {r['source']} — {r['ref']}")
    prompt=f"Question: {question}\nChallenge: {challenge or '(none)'}\nAnalytics: {analytics}\nEvidence:\n"+"\n".join(evidence or ["No matching evidence found."])
    answer=_ask(prompt)
    # Keep model citations tied to retrieved evidence; append a concrete source key for each label.
    if citations and not answer.startswith(("AI answers require", "The Gemini AI", "The Nvidia AI", "Gemini rejected", "Nvidia rejected")):
        answer += "\n\nSources: " + "; ".join(citations)
    elif not citations:
        answer += "\n\nNo matching uploaded evidence was retrieved; treat any generated interpretation as unsupported."
    return {"answer":answer,"citations":citations}

def make_plan(index,analytics):
    hits=index.search("goals priorities challenges habits lessons next year",8)
    evidence="\n".join(f"[{i}] {r['source']} {r['ref']}: {r['text'][:800]}" for i,(r,_) in enumerate(hits,1))
    return _ask(f"Create exactly three realistic priorities, recommended habits, potential risks, and actionable month-by-month milestones grounded in these data. Label suggestions as recommendations, not facts. If evidence is insufficient, say so. Analytics: {analytics}\nEvidence:\n{evidence}")
