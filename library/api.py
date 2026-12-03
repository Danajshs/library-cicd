"""REST API (FastAPI) — core логикасының үстіндегі жұқа қабат.

Іске қосу:  uvicorn library.api:app --port 8000
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from library import __version__
from library.core import LibraryError, demo_library

app = FastAPI(title="Кітапхана жүйесі API", version=__version__)
LIB = demo_library()


class BorrowIn(BaseModel):
    book_id: int
    member: str


@app.get("/health")
def health():
    return {"status": "ok", "version": __version__}


@app.get("/books")
def books(q: str = "", genre: str = ""):
    return [vars(b) for b in LIB.search(q, genre)]


@app.post("/borrow", status_code=201)
def borrow(data: BorrowIn):
    try:
        loan = LIB.borrow(data.book_id, data.member)
    except LibraryError as e:
        raise HTTPException(400, str(e)) from e
    return {"book_id": loan.book_id, "due_date": loan.due_date.isoformat()}
