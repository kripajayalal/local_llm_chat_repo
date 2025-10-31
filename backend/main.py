from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
import requests

app = FastAPI()

# Allow frontend to access API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

OLLAMA_URL = "http://localhost:11434/api/generate"

@app.post("/chat")
async def chat(request: Request):
    data = await request.json()
    message = data.get("message", "")
    
    # Call local Ollama LLM
    response = requests.post(OLLAMA_URL, json={
        "model": "llama3",  # or other model you’ve pulled
        "prompt": message,
        "stream": False
    }) 

    res_json = response.json()
    return {"response": res_json.get("response", "")}
