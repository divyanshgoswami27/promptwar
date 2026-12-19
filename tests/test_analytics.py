from core.analytics import analyze
def test_empty_structured_data_is_safe():
 a=analyze([]); assert a["monthly"]==[] and a["expenses"] is None
