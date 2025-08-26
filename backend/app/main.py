import os
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .models import AskRequest, AskResponse, UploadResponse
from .rag import build_index_from_pdf, ask

app = FastAPI(title="RAG Q&A (PDF) – FastAPI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/upload", response_model=UploadResponse)
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only .pdf files are supported")
    tmp_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(tmp_dir, exist_ok=True)
    tmp_path = os.path.join(tmp_dir, f"upload_{file.filename}")
    try:
        with open(tmp_path, "wb") as f:
            f.write(await file.read())
        doc_id = build_index_from_pdf(tmp_path)
        return UploadResponse(doc_id=doc_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        try: os.remove(tmp_path)
        except Exception: pass

# @app.post("/ask", response_model=AskResponse)
# async def ask_route(payload: AskRequest):
#     try:
#         result = ask(payload.doc_id, payload.question, top_k=payload.top_k)
#         return AskResponse(**result)
#     except FileNotFoundError:
#         raise HTTPException(status_code=404, detail="Document not found. Upload first.")
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: AskRequest):
    idx = DocumentIndex.load(request.doc_id)
    question = request.question
    references = idx.search(question, top_k=request.top_k)

    # simple keyword filter: pull lines that match the question keyword(s)
    keywords = [w.lower() for w in question.split()]
    answer_lines = []

    for ref in references:
        for line in ref.split("\n"):
            if any(kw in line.lower() for kw in keywords):
                answer_lines.append(line.strip())

    if answer_lines:
        clean_answer = "Here are the matching dishes:\n- " + "\n- ".join(answer_lines)
    else:
        clean_answer = "Sorry, I could not find any dishes related to your question."

    return {
        "doc_id": request.doc_id,
        "question": request.question,
        "top_k": request.top_k,
        "answer": clean_answer,
        "references": references
    }

