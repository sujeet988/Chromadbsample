import os
import tempfile
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace as Obj

from fastapi.testclient import TestClient
import ingest
import vector_store
from main import app


def test_search_and_chat():
    with tempfile.TemporaryDirectory() as folder, patch.object(ingest, "DATA_DIR", Path(folder)), \
         patch.object(vector_store, "database", return_value=vector_store.chromadb.EphemeralClient()), \
         patch.dict(os.environ, COLLECTION="sample-test", ANTHROPIC_API_KEY="fake",
                    FOUNDRY_PROJECT_ENDPOINT="https://example.org/api/projects/demo", FOUNDRY_EMBEDDING_DEPLOYMENT="embed"):
        path = Path(folder) / "test.txt"
        path.write_text("a" * 501)
        ingest.ingest("local")
        assert ingest.collection("local").count() == 2
        path.write_text("Chroma stores vectors.")
        ingest.ingest("local")
        assert ingest.collection("local").count() == 1
        client = TestClient(app)
        body = dict(question="What does Chroma store?", embedding="local",
                    provider="claude", model="test-claude")
        with patch("llm.Anthropic") as api:
            call = api.return_value.__enter__.return_value.messages.create
            call.return_value = Obj(content=[Obj(type="text", text="Vectors")],
                usage=Obj(input_tokens=12, output_tokens=2, cache_read_input_tokens=None,
                          cache_creation_input_tokens=None))
            result = client.post("/ask", json=body).json()
            assert result["total_tokens"] == 14 and result["results"][0]["source"] == path.name
            assert call.call_args.kwargs["model"] == "test-claude"
        with patch("llm.AIProjectClient") as project:
            factory = project.return_value.__enter__.return_value.get_openai_client
            embedding = chat = factory
            embedding.return_value.__enter__.return_value.embeddings.create.return_value = Obj(
                data=[Obj(index=0, embedding=[1., 0.])], usage=Obj(prompt_tokens=5))
            ingest.ingest("foundry")
            chat.return_value.__enter__.return_value.responses.create.return_value = Obj(
                output_text="Vectors", usage=Obj(input_tokens=10, output_tokens=2))
            body.update(provider="foundry", embedding="foundry", model="deployment")
            result = client.post("/ask", json=body).json()
            assert factory.call_args_list[0].kwargs == {"base_url": "https://example.org/openai/v1/"}
            assert factory.call_args_list[-1].kwargs == {}
            assert result["total_tokens"] == 12 and result["embedding_input_tokens"] == 5


if __name__ == "__main__":
    test_search_and_chat()
