"""Shared search and ingestion helpers for Chroma local or Azure Foundry embeddings."""
from functools import lru_cache
import hashlib
import os
from pathlib import Path
from typing import Literal

import chromadb
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction
from llm import foundry_client, required

ROOT = Path(__file__).resolve().parent

Embedding = Literal["local", "foundry"]
DEFAULT = os.getenv("EMBEDDING_PROVIDER", "local")



@lru_cache
def database():
    return chromadb.PersistentClient(path=str(ROOT / os.getenv("CHROMA_PATH", "chroma_store")))


def collection(provider, create=False):
    name = os.getenv("COLLECTION", "docs")
    if provider == "foundry":
        identity = required("FOUNDRY_PROJECT_ENDPOINT").rstrip("/") + "/" + required("FOUNDRY_EMBEDDING_DEPLOYMENT")
        name += "-foundry-" + hashlib.sha256(identity.encode()).hexdigest()[:16]
    elif provider != "local":
        raise ValueError("Invalid embedding provider")
    db = database()
    method = db.get_or_create_collection if create else db.get_collection
    return method(name=name, embedding_function=None)


@lru_cache
def local_model():
    return DefaultEmbeddingFunction()


def embed(provider, texts):
    if provider == "local":
        return local_model()(texts), None
    with foundry_client(embeddings=True) as client:
        response = client.embeddings.create(
            model=required("FOUNDRY_EMBEDDING_DEPLOYMENT"), input=texts)
    return [item.embedding for item in sorted(response.data, key=lambda x: x.index)], response.usage.prompt_tokens
