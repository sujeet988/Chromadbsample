"""
ingest.py - Load text files into the Chroma vector database.

HOW IT WORKS (big picture)
    data/*.txt  ->  split into chunks  ->  Chroma embeds each chunk  ->  saved in ./chroma_store

    1. READ    : read every .txt file in the data/ folder
    2. CHUNK   : cut each file into small pieces (~500 characters)
    3. EMBED   : Chroma turns each chunk into a vector (list of numbers) using its
                 default LOCAL model (all-MiniLM-L6-v2). No API key needed.
    4. STORE   : the chunk text + vector + source file name are saved on disk

    Later, main.py embeds the user's question with the SAME model and asks Chroma
    for the chunks whose vectors are closest to the question.

RUN:  python ingest.py
"""

import os
import glob
import chromadb
from dotenv import load_dotenv

load_dotenv()  # read settings from the .env file

CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_store")
COLLECTION_NAME = os.getenv("COLLECTION", "docs")
DATA_DIR = "data"
CHUNK_SIZE = 500  # max characters per chunk

# ---------------------------------------------------------------------------
# Setup: open (or create) the local database and the collection.
# A collection is like a table that holds our chunks and their vectors.
# No embedding_function is passed, so Chroma uses its default local model.
# ---------------------------------------------------------------------------
client = chromadb.PersistentClient(path=CHROMA_PATH)
collection = client.get_or_create_collection(COLLECTION_NAME)


def chunk(text: str, size: int = CHUNK_SIZE) -> list[str]:
    """Split text into pieces of about `size` characters.

    Paragraphs (separated by a blank line) are kept whole and grouped together
    until adding another one would go over `size`. Then a new chunk starts.
    """
    paras = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks, current = [], ""
    for p in paras:
        if len(current) + len(p) > size and current:
            chunks.append(current)  # current chunk is full, save it
            current = p             # start a new chunk with this paragraph
        else:
            current = f"{current}\n\n{p}".strip()  # add paragraph to current chunk
    if current:
        chunks.append(current)  # save the last chunk
    return chunks


def main():
    """Read data/*.txt, chunk it, and store the chunks in Chroma."""
    print(f"[1/4] Looking for text files in '{DATA_DIR}/' ...")
    files = sorted(glob.glob(f"{DATA_DIR}/*.txt"))
    if not files:
        print(f"      No .txt files found. Add some to '{DATA_DIR}/' and run again.")
        return
    print(f"      Found {len(files)} file(s): {[os.path.basename(f) for f in files]}")

    ids, documents, metadatas = [], [], []

    print("[2/4] Reading and chunking each file ...")
    for path in files:
        name = os.path.basename(path)
        with open(path, encoding="utf-8") as f:
            pieces = chunk(f.read())
        print(f"      {name}: {len(pieces)} chunk(s)")
        for i, piece in enumerate(pieces):
            ids.append(f"{name}-{i}")          # unique id, e.g. sample.txt-0
            documents.append(piece)            # the text itself
            metadatas.append({"source": name})  # where it came from

    print("[3/4] Embedding and storing in Chroma (first run downloads the model, ~80 MB) ...")
    # upsert = insert new ids, update existing ones. Safe to re-run without duplicates.
    collection.upsert(ids=ids, documents=documents, metadatas=metadatas)

    print("[4/4] Done.")
    print(f"      Chunks added/updated this run : {len(documents)}")
    print(f"      Total chunks in '{COLLECTION_NAME}'   : {collection.count()}")
    print(f"      Database location             : {os.path.abspath(CHROMA_PATH)}")

    # Preview the first chunk so you can see what was stored.
    print("\nSample stored chunk:")
    print(f"  id     : {ids[0]}")
    print(f"  source : {metadatas[0]['source']}")
    print(f"  text   : {documents[0][:200]}{'...' if len(documents[0]) > 200 else ''}")


if __name__ == "__main__":
    main()
