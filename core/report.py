import html

def build_report(records,analytics,plan="No plan generated in this session."):
    if not isinstance(plan, str) or not plan.strip():
        plan = "No plan generated in this session."
    monthly=html.escape(str(analytics.get("monthly",[]))); obs="".join(f"<li>{html.escape(x)}</li>" for x in analytics.get("observations",[]))
    sources="".join(f"<li>{html.escape(r['source'])} — {html.escape(r['ref'])}: {html.escape(r['text'][:320])}</li>" for r in records[:60])
    return f"""<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width'><title>YearLens Review</title><style>body{{font:16px system-ui;max-width:850px;margin:40px auto;padding:0 20px;color:#172033}}h1{{color:#3156a6}}section{{margin:2em 0}}li{{margin:.6em 0}}</style></head><body><h1>YearLens AI · Year in Review</h1><p>Evidence-backed summary generated from {len(records)} records.</p><section><h2>Executive summary</h2><p>This report summarizes the uploaded data. It does not infer events absent from the evidence.</p><ul>{obs}</ul></section><section><h2>Monthly patterns</h2><pre>{monthly}</pre></section><section><h2>Lessons and next-year action plan</h2><pre>{html.escape(plan)}</pre></section><section><h2>Supporting evidence</h2><ul>{sources}</ul></section></body></html>"""
