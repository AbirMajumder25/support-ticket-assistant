"""FastAPI app.  Run:  uvicorn app.main:app --reload   then open http://127.0.0.1:8000/docs"""
from fastapi import FastAPI, Query
from pydantic import BaseModel, Field

from app.service import TicketAssistant

app = FastAPI(
    title="Support Ticket Assistant",
    description="Answers IT support questions from similar past tickets (retrieval-augmented generation).",
    version="1.0.0",
)
assistant = TicketAssistant()


class Question(BaseModel):
    question: str = Field(..., min_length=3, examples=["My VPN does not connect from home"])
    k: int = Field(5, ge=1, le=20, description="How many similar tickets to use")


@app.get("/health")
def health():
    return {"status": "ok", "retriever": assistant.index.retriever_name, "tickets": len(assistant.index.tickets)}


@app.get("/search")
def search(q: str = Query(..., min_length=3), k: int = Query(5, ge=1, le=20)):
    return {"query": q, "results": assistant.search(q, k=k)}


@app.post("/ask")
def ask(body: Question):
    return assistant.ask(body.question, k=body.k)


@app.get("/stats")
def stats():
    return assistant.stats()
