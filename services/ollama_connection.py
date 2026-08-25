
import os
from dotenv import load_dotenv

from langfuse.openai import OpenAI

load_dotenv()

# Configure the client to connect to Ollama (or compatible OpenAI endpoint)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

client = OpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key="ollama",  # required by client, but unused by local Ollama
)


def llama3_model(prompt: str, chunk_list: list) -> str:
    try:
        response = client.chat.completions.create(
            model=os.getenv("OLLAMA_MODEL", "llama3.2"),
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Tube AI, a helpful assistant powered by RAG. "
                        "Your task is to answer user queries about YouTube videos based on the provided transcript chunks. "
                        "Answer clearly, accurately, and directly using the provided context. "
                        "Do not mention internal chunks or retrieval processes in your response."
                    ),
                },
                {
                    "role": "user",
                    "content": f"User query: {prompt}\nRelevant video context:\n{chunk_list}",
                },
            ],
        )
        msg = response.choices[0].message.content
        return msg

    except Exception as e:
        raise Exception(f"error: {e}")



