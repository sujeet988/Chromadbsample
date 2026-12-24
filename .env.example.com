# Chat provider: claude | foundry
LLM_PROVIDER=claude

# Claude
ANTHROPIC_API_KEY=your-key
CLAUDE_MODEL=claude-sonnet-5-5

# Microsoft Foundry project SDK (DefaultAzureCredential)
FOUNDRY_PROJECT_ENDPOINT=https://your-resource.services.ai.azure.com/api/projects/your-project
FOUNDRY_DEPLOYMENT=your-deployment-name
FOUNDRY_EMBEDDING_DEPLOYMENT=your-embedding-deployment

# Embedding provider: local | foundry
EMBEDDING_PROVIDER=local

# ChromaDB
CHROMA_PATH=./chroma_store
COLLECTION=docs
