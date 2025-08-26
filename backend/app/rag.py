import os
import uuid
import pickle
from typing import List, Tuple, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .utils import extract_text_from_pdf, chunk_text

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

class DocumentIndex:
    def __init__(self, doc_id: str, chunks: List[str], vectorizer: TfidfVectorizer, matrix):
        self.doc_id = doc_id
        self.chunks = chunks
        self.vectorizer = vectorizer
        self.matrix = matrix

    def save(self):
        path = os.path.join(DATA_DIR, f"{self.doc_id}.pkl")
        with open(path, "wb") as f:
            pickle.dump(self, f)

    @staticmethod
    def load(doc_id: str) -> "DocumentIndex":
        path = os.path.join(DATA_DIR, f"{doc_id}.pkl")
        if not os.path.exists(path):
            raise FileNotFoundError(f"Index for {doc_id} not found")
        with open(path, "rb") as f:
            return pickle.load(f)

def build_index_from_pdf(file_path: str) -> str:
    text = extract_text_from_pdf(file_path)
    if not text or len(text.strip()) == 0:
        raise ValueError("No extractable text found in PDF.")
    chunks = chunk_text(text)
    if not chunks:
        raise ValueError("Document chunking produced no content.")
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english",   max_df=1.0, min_df=1)
    matrix = vectorizer.fit_transform(chunks)
    doc_id = str(uuid.uuid4())
    idx = DocumentIndex(doc_id, chunks, vectorizer, matrix)
    idx.save()
    return doc_id

def retrieve(index: DocumentIndex, query: str, top_k: int = 4):
    q_vec = index.vectorizer.transform([query])
    sims = cosine_similarity(q_vec, index.matrix).ravel()
    top_idx = np.argsort(-sims)[:top_k]
    return [(int(i), float(sims[i])) for i in top_idx]

def format_context(chunks: List[str]) -> str:
    numbered = [f"[{i+1}] {c}" for i, c in enumerate(chunks)]
    return "\n\n".join(numbered)

def answer_with_openai(context: str, question: str) -> Optional[str]:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        system = (
            "You are a helpful RAG assistant. Answer only with facts from the provided context. "
            "If the answer isn't in the context, say you don't have enough information from the document."
        )
        user = f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0.2,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return None

def answer_extractive(chunks: List[str], question: str) -> str:
    joined = "\n\n---\n\n".join(chunks)
    preface = (
        "I couldn't access a generative model. Here's the most relevant content from the document. "
        "Your answer should be contained within these excerpts:\n\n"
    )
    return preface + joined

def ask(doc_id: str, question: str, top_k: int = 4):
    index = DocumentIndex.load(doc_id)
    hits = retrieve(index, question, top_k=top_k)
    top_chunks = [index.chunks[i] for i, _ in hits]
    context = format_context(top_chunks)
    generated = answer_with_openai(context, question)
    if generated is None:
        generated = answer_extractive(top_chunks, question)
    return {"doc_id": doc_id, "question": question, "top_k": top_k, "answer": generated, "references": top_chunks}
