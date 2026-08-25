import chromadb
from sentence_transformers import SentenceTransformer

from config import HF_TOKEN

# Load embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')


def user_query(user_input: str, video_id: str):
    # Connect to local DB
    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_collection(video_id)

    try:
        query_embeddings = model.encode(user_input).tolist()

        results = collection.query(
            query_embeddings=[query_embeddings],
            n_results=3
        )
        context = results["documents"]

        return context

    except Exception as e:
        raise Exception(f"error: {e}")



