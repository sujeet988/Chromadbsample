"""Run python ingest.py to index the text files in data/."""
import argparse

from vector_store import DEFAULT, ROOT, collection, embed

DATA_DIR = ROOT / "data"
CHUNK_SIZE = 500


def chunk(text):
    """Split into 500-character chunks without overlap."""
    return [text[i:i + CHUNK_SIZE] for i in range(0, len(text), CHUNK_SIZE)]


def ingest(provider=DEFAULT):
    store = collection(provider, create=True)
    old_ids = set(store.get(include=[], where={"source": {"$ne": ""}})["ids"])
    count = 0
    total_tokens = 0

    for file in sorted(DATA_DIR.glob("*.txt")):
        text = file.read_text(encoding="utf-8-sig").strip()
        chunks = [part for part in chunk(text) if part.strip()]

        for start in range(0, len(chunks), 32):
            batch = chunks[start:start + 32]
            ids = [f"{file.name}-{start + i}" for i in range(len(batch))]
            vectors, tokens = embed(provider, batch)
            store.upsert(
                ids=ids,
                documents=batch,
                embeddings=vectors,
                metadatas=[{"source": file.name} for _ in batch],
            )
            old_ids.difference_update(ids)
            count += len(batch)
            total_tokens += tokens or 0

    if not count:
        print("No text found in data/. Existing index unchanged.")
        return

    # Remove chunks from deleted or shortened files.
    stale = list(old_ids)
    for start in range(0, len(stale), 32):
        store.delete(ids=stale[start:start + 32])

    print(f"Indexed {count} chunks in {store.name}")
    if provider == "foundry":
        print(f"Embedding input tokens: {total_tokens}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--embedding", choices=["local", "foundry"], default=DEFAULT)
    ingest(parser.parse_args().embedding)
