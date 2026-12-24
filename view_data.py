from vector_store import collection

store = collection("local")

print("Total chunks:", store.count())

results = store.get(
    include=["documents", "metadatas", "embeddings"]
)

for i in range(len(results["ids"])):
    print("ID:", results["ids"][i])
    print("Text:", results["documents"][i])
    print("Metadata:", results["metadatas"][i])
    print("Embedding:", results["embeddings"][i][:5])
    print("Dimensions:", len(results["embeddings"][i]))
    print("-" * 50)