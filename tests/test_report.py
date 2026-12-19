from core.report import build_report

def test_report_includes_plan_and_escapes_uploaded_text():
 r=build_report([{"source":"x.html","ref":"page 1","text":"<script>alert(1)</script>"}],{"monthly":[],"observations":[]},"Use < evidence")
 assert "Use &lt; evidence" in r and "&lt;script&gt;" in r and "<script>alert" not in r
