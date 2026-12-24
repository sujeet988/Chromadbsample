# Chroma document search and chat

Run in PowerShell with Python 3.10+ and an activated virtual environment.

    pip install -r requirements.txt
    if (!(Test-Path .env)) { Copy-Item .env.example.com .env }
    python ingest.py
    uvicorn main:app --reload

Open http://127.0.0.1:8000/docs. Keep this unauthenticated demo on localhost.

## Search

POST /search with the following JSON. Local Chroma MiniLM downloads once and needs no key.

    {"question":"What does the document cover?", "embedding":"local", "top_k":3}

The script splits UTF-8 data/*.txt into fixed 500-character chunks without overlap (the last can be shorter) before Chroma indexing.
Dedicate COLLECTION to these files. A successful nonempty rerun removes stale source chunks.
Empty input leaves the collection unchanged. Stop the API before reindexing.

For Azure OpenAI-compatible Foundry deployments configure FOUNDRY_ENDPOINT, FOUNDRY_API_KEY,
FOUNDRY_API_VERSION and FOUNDRY_EMBEDDING_DEPLOYMENT. Run python ingest.py --embedding foundry
to send chunks for embedding and build a separate collection. Select "embedding":"foundry"
to embed questions remotely. EMBEDDING_PROVIDER sets the default. Reindex after model changes.

## Chat

POST /ask with either example. Both can use either embedding index.

    {"question":"Summarize the document", "provider":"claude", "embedding":"local"}
    {"question":"Summarize the document", "provider":"foundry", "model":"your-chat-deployment"}

Set ANTHROPIC_API_KEY and CLAUDE_MODEL for direct Claude access. For Foundry chat use
the Azure settings above and FOUNDRY_DEPLOYMENT. The optional model field overrides
the respective Claude model ID or Azure deployment. LLM_PROVIDER sets the default provider.
Restart after editing .env. Chat sends the question and retrieved text to that provider.

input_tokens includes instructions, context and question. output_tokens and total_tokens
refer to chat usage. Missing usage is null. embedding_input_tokens is separate and null
for local embeddings. Run python test_api.py for local retrieval and mocked cloud tests.
