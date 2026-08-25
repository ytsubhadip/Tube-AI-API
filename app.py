import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from services.chunk_extractor import chunk_extractor
from services.embedding import _chromadb_text_to_vector
from services.ollama_connection import llama3_model
from services.query import user_query


# Request models
class UserURL(BaseModel):
    url: str


class UserQuery(BaseModel):
    query: str
    video_id: str


# Aliases for backward compatibility
userURL = UserURL
userQuery = UserQuery

app = FastAPI(
    title="Tube RAG API",
    description="Ask questions about any YouTube video from your chat box without needing to watch the full video.",
    version="1.0.0",
)


@app.get("/")
async def home():
    return {"message": "Welcome to Tube RAG API"}


@app.post("/youtube_url")
async def text_extractor(data: UserURL):
    try:
        result = chunk_extractor(data.url)
        res = _chromadb_text_to_vector(result["text"], result["video_id"])
        return res
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid YouTube URL: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process YouTube video: {e}")


# Deprecated alias to maintain backward compatibility with old typo
@app.post("/yourube_url", deprecated=True, include_in_schema=False)
async def deprecated_text_extractor(data: UserURL):
    return await text_extractor(data)


@app.post("/query")
async def ask_query(query: UserQuery):
    try:
        result = user_query(query.query, query.video_id)
        if not result or not result[0]:
            raise HTTPException(status_code=404, detail="No relevant context found for this video ID.")
            
        ai_response = llama3_model(query.query, result[0])
        return {"message": str(ai_response)}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process query: {e}")
