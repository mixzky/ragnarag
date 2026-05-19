# Ragnarok RAG System

A comprehensive Retrieval-Augmented Generation (RAG) assistant for Ragnarok Online. Ask questions about monsters, their stats, drops, weaknesses, and spawn locations, and receive detailed, intelligent answers complete with monster sprite images!

## How It Works

1. **Data Ingestion**: The system processes structured JSON data of Ragnarok monsters, extracting rich details including base stats, elemental damage modifiers, skills, drop tables, and map spawn rates.
2. **Local Vector Database**: It generates dense vector embeddings of each monster locally using a free HuggingFace model (`sentence-transformers/all-MiniLM-L6-v2`) and stores them in ChromaDB.
3. **Retrieval**: When you ask a question, the backend retrieves the top 5 most relevant monsters based on semantic similarity.
4. **Generation**: Anthropic's Claude LLM synthesizes the retrieved context into a helpful, conversational answer and uses Markdown to render the monster's image directly into the chat.
5. **Modern Frontend**: A beautiful React + Vite frontend running with TailwindCSS and Framer Motion handles the chat interface and natively renders the Markdown and images.

## Setup & Installation

### 1. Backend (Python API)

1. Navigate to the project root directory.
2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy the `.env.example` to `.env` and add your Anthropic API Key:
   ```bash
   ANTHROPIC_API_KEY=your_api_key_here
   ```
4. Start the FastAPI backend server using Uvicorn:
   ```bash
   uvicorn server:app --port 8000
   ```
   *Note: On the first run, the system will automatically process the `monsters.json` data and generate the local Chroma vector database (`chroma_db_v2`). This may take a minute.*

### 2. Frontend (React + Vite)

1. Open a separate terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install the Node modules:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
4. Open your browser to `http://localhost:5173` and start chatting!

## Technologies Used
* **LangChain & LCEL**
* **ChromaDB** (Local Vector Store)
* **Anthropic API** (Claude)
* **HuggingFace** (`sentence-transformers`)
* **FastAPI**
* **React** / **Vite** / **TailwindCSS** / **Framer Motion**
