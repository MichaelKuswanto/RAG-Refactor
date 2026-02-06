import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from embedding import EmbeddingService
from store import DocumentStore
from workflow import RagWorkflow

app = FastAPI(title="Learning RAG Demo")

# Wire services together (explicit dependencies)
embedding_service = EmbeddingService()
document_store = DocumentStore()
rag_workflow = RagWorkflow(embedding_service, document_store)


# --- API ENDPOINTS (same external API as before) ---
class QuestionRequest(BaseModel):
    question: str


@app.post("/ask")
def ask_question(req: QuestionRequest):
    start = time.time()
    try:
        result = rag_workflow.invoke(req.question)
        return {
            "question": req.question,
            "answer": result.get("answer"),
            "context_used": result.get("context", []),
            "latency_sec": round(time.time() - start, 3),
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class DocumentRequest(BaseModel):
    text: str


@app.post("/add")
def add_document(req: DocumentRequest):
    try:
        emb = embedding_service.embed(req.text)
        doc_id = document_store.add(req.text, emb)
        return {"id": doc_id, "status": "added"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status")
def status():
    return {
        "qdrant_ready": document_store.using_qdrant,
        "in_memory_docs_count": len(document_store.docs_memory),
        "graph_ready": rag_workflow.chain is not None,
    }