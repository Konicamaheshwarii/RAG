from typing import List
from pypdf import PdfReader

def extract_text_from_pdf(file_path: str) -> str:
    reader = PdfReader(file_path)
    texts = []
    for page in reader.pages:
        try:
            txt = page.extract_text() or ""
        except Exception:
            txt = ""
        texts.append(txt)
    return "\n".join(texts)

def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 200) -> List[str]:
    text = text.replace("\r", " ").replace("\t", " ")
    text = "\n".join([ln.strip() for ln in text.splitlines() if ln.strip()])
    chunks = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + chunk_size, n)
        chunk = text[start:end]
        if end < n:
            next_period = text.find(".", end, min(n, end + 200))
            if next_period != -1:
                chunk = text[start:next_period+1]
                end = next_period + 1
        chunks.append(chunk.strip())
        start = max(end - overlap, 0) if end < n else end
        if start == end:
            break
    return [c for c in chunks if len(c.split()) > 3]
