from core.retrieval import EvidenceIndex
def test_lexical_fallback_finds_matching_source():
 r=[{"text":"work was busy","source":"journal.txt","ref":"section 1"}]
 assert EvidenceIndex(r,None,"lexical").search("busy work")[0][0]["source"]=="journal.txt"
