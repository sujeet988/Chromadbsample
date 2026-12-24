# Pick one: claude | foundry
LLM_PROVIDER=claude

# Claude
ANTHROPIC_API_KEY=your-key
CLAUDE_MODEL=claude-sonnet-5-5

# Azure AI Foundry (Azure OpenAI-compatible deployment)
FOUNDRY_ENDPOINT=https://your-resource.openai.azure.com/
FOUNDRY_API_KEY=your-key
FOUNDRY_DEPLOYMENT=your-deployment-name
FOUNDRY_API_VERSION=2024-10-21

CHROMA_PATH=./chroma_store
COLLECTION=docs
EMBEDDING_PROVIDER=local
FOUNDRY_EMBEDDING_DEPLOYMENT=your-embedding-deployment
