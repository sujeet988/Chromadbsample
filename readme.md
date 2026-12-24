### how to  run the applciation

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # then fill in keys
python ingest.py
uvicorn main:app --reload
```

### What you need before running

- **Python 3.10 or newer** (`llm.py` uses the `str | None` type syntax).
- **One LLM credential**, depending on the provider you pick:
  - Claude: `ANTHROPIC_API_KEY`.
  - Foundry: `FOUNDRY_ENDPOINT`, `FOUNDRY_API_KEY` and `FOUNDRY_DEPLOYMENT` (the deployment name you gave the model in Azure AI Foundry).
- **No key for embeddings.** Chroma embeds locally. The first `ingest.py` run downloads about 80 MB of model files, so internet is needed then.

### What each command does

| Command | Purpose |
|---|---|
| `python -m venv .venv` | Creates an isolated Python environment. |
| `.venv\Scripts\activate` | Turns that environment on (prompt shows `(.venv)`). Do this in every new terminal. |
| `pip install -r requirements.txt` | Installs FastAPI, uvicorn, chromadb, anthropic, openai and python-dotenv. |
| `copy .env.example .env` | Creates your real config file. Fill in the keys and `LLM_PROVIDER`. |
| `python ingest.py` | Reads `data/*.txt`, chunks it, embeds each chunk and saves the vectors to `./chroma_store`. |
| `uvicorn main:app --reload` | Starts the API at http://127.0.0.1:8000, restarting on code changes. |

### How a request flows

1. You POST a question to `/ask`.
2. Chroma embeds the question and returns the `top_k` closest chunks.
3. Those chunks are put into a prompt as context.
4. The selected LLM (Claude or Foundry) answers from that context only.
5. The response includes the answer and the source files.

### Things to know

- **Re-run `ingest.py`** whenever you add or change files in `data/`. It uses upsert, so reruns don't create duplicates.
- **Switching providers:** change `LLM_PROVIDER` in `.env` and restart, or send `"provider": "foundry"` in the request body to switch per call.
- **"No documents ingested" (404):** you skipped `ingest.py`, or it found no `.txt` files in `data/`.
- **Activation blocked:** if PowerShell refuses to run `activate`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.
- **Test page:** http://127.0.0.1:8000/docs is a built-in Swagger page where you can try `/ask` from the browser.

### Embedding model: local default (no API key)

This project uses Chroma's built-in default embedding model, **all-MiniLM-L6-v2**. It runs on your machine through ONNX, so there is no API key, no cost and no data sent to a third party.

**How to use it**

1. Do not pass `embedding_function` anywhere. Create the collection exactly like this in both `ingest.py` and `main.py`:
   ```python
   collection = client.get_or_create_collection(os.getenv("COLLECTION", "docs"))
   ```
2. Run `python ingest.py`. On the first run Chroma downloads the model (about 80 MB) to `~/.cache/chroma/onnx_models/`. After that it works offline.
3. Start the API with `uvicorn main:app --reload`. Questions sent to `/ask` are embedded with the same model automatically.

**Rules**

- `ingest.py` and `main.py` must use the same embedding model. Using the default in both satisfies this.
- If you ever switch to another model, delete the `chroma_store/` folder and run `python ingest.py` again. Vectors from different models are not compatible.
- The default model is fine for English text and small samples. For better quality or other languages, use a different embedding model.
