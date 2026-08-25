import os

from langchain_text_splitters import RecursiveCharacterTextSplitter
from google import genai

import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import SentenceTransformer

from config import GOOGLE_API_KEY, HF_TOKEN

# ChromaDB embedding model configuration
model = SentenceTransformer("all-MiniLM-L6-v2")


def _gemini_text_to_vector(document: str):
    """This function is used to convert long text into small chunks and store them in a vector database."""
    # Gemini embedding model configuration
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
    
    try:
        embeddings = []
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=0)
        chunks = text_splitter.split_text(document)
        for chunk in chunks:
            response = client.models.embed_content(
                model="gemini-embedding-001",
                contents=chunk
            )
            embeddings.append(response.embeddings[0].values)

    except Exception as e:
        print(f"Error: {e}")
        embeddings = []

    return embeddings


def _chromadb_text_to_vector(document: str, video_id: str):
    print("Video_id:", video_id)

    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection(
        name=f"{video_id}"
    )

    try:
        # Generate chunks
        text_split = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=0)
        chunks = text_split.split_text(document)

        # Generate embeddings
        embeddings = model.encode(chunks).tolist()

        # Generate IDs
        ids = [f"{video_id}_chunk{i}" for i in range(len(chunks))]

        # Metadata
        metadata = [{
            "video_id": video_id,
            "chunk_number": i
        }
            for i in range(len(chunks))
        ]

        # Store or update data in ChromaDB
        collection.upsert(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadata
        )

        return {"message": "✅ Data stored successfully!", "video_id": video_id}
    except Exception as e:
        raise Exception(f"error: {e}")

