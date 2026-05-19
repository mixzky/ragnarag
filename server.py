import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rag_app import load_and_format_data, get_vectorstore, setup_rag_chain

app = FastAPI(title="Ragnarok Monster RAG API")

# Allow requests from Vite dev server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variable to store the chain
rag_chain = None

@app.on_event("startup")
async def startup_event():
    global rag_chain
    print("Initializing RAG chain...")
    try:
        documents = load_and_format_data("monsters.json")
        vectorstore = get_vectorstore(documents)
        rag_chain = setup_rag_chain(vectorstore)
        print("RAG chain initialized successfully!")
    except Exception as e:
        print(f"Error initializing RAG chain: {e}")

class ChatRequest(BaseModel):
    query: str

class ChatResponse(BaseModel):
    answer: str

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    if rag_chain is None:
        raise HTTPException(status_code=500, detail="RAG chain not initialized")
    
    try:
        response = rag_chain.invoke(request.query)
        return ChatResponse(answer=response)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
