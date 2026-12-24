import os
from typing import Literal

import chromadb
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from vector_store import DEFAULT, Embedding, collection, embed
from llm import ConfigurationError, answer

app = FastAPI(title="Chroma document search")


class Search(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, validate_default=True, extra="forbid")
    question: str = Field(min_length=1, max_length=4000)
    top_k: int = Field(default=3, ge=1, le=20)
    embedding: Embedding = DEFAULT


class Ask(Search):
    provider: Literal["claude", "foundry"] = os.getenv("LLM_PROVIDER", "claude")
    model: str | None = Field(default=None, min_length=1, pattern=r"^[a-zA-Z0-9._-]+$")


@app.post("/search")
def search(request: Search):
    try:
        store = collection(request.embedding)
        count = store.count()
        if not count:
            raise chromadb.errors.NotFoundError("Empty index")
        vectors, tokens = embed(request.embedding, [request.question])
        hits = store.query(query_embeddings=vectors, n_results=min(count, request.top_k))
    except chromadb.errors.NotFoundError:
        raise HTTPException(404, f"Run python ingest.py --embedding {request.embedding}")
    except ConfigurationError as exc:
        raise HTTPException(503, str(exc))
    except Exception as exc:
        raise HTTPException(502, "Search failed. Check embedding configuration.") from exc
    results = [dict(id=id_, text=text, source=meta["source"], distance=distance)
               for id_, text, meta, distance in zip(
                   hits["ids"][0], hits["documents"][0], hits["metadatas"][0], hits["distances"][0])]
    return dict(results=results, embedding=request.embedding, embedding_input_tokens=tokens)


@app.post("/ask")
def ask(request: Ask):
    matches = search(request)
    try:
        reply = answer(request.provider, request.model, request.question, matches["results"])
    except ConfigurationError as exc:
        raise HTTPException(503, str(exc))
    except Exception as exc:
        raise HTTPException(502, "Chat failed. Check provider credentials and model.") from exc
    return {**matches, **reply}
