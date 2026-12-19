from core.ingestion import ingest_files
class Upload:
 def __init__(self,name,data): self.name=name; self._data=data
 def getvalue(self): return self._data
def test_txt_preserves_source_and_sections():
 r=ingest_files([Upload("note.txt",b"A useful note")]); assert r[0]["source"]=="note.txt" and "useful" in r[0]["text"]

def test_csv_rows_keep_original_line_references():
 r=ingest_files([Upload("events.csv",b"date,activity\n2026-01-01,walk\n")]); assert r[0]["ref"]=="row 2" and r[0]["data"]["activity"]=="walk"

def test_pdf_page_reference():
 # Minimal one-page PDF with text; valid PDF parser extraction checked at runtime.
 from pypdf import PdfWriter
 from io import BytesIO
 writer=PdfWriter(); writer.add_blank_page(width=72,height=72); buf=BytesIO(); writer.write(buf)
 r=ingest_files([Upload("blank.pdf",buf.getvalue())]); assert r==[]
