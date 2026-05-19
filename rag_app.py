import json
import os
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_anthropic import ChatAnthropic
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

load_dotenv()

# We need ANTHROPIC_API_KEY in the environment
if "ANTHROPIC_API_KEY" not in os.environ:
    print("WARNING: ANTHROPIC_API_KEY not found in environment variables.")

def load_and_format_data(json_path):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    documents = []
    for monster in data:
        name = monster.get("monster_info", "Unknown")
        monster_id = monster.get("monster_id", "Unknown")
        size = monster.get("size", "Unknown")
        race = monster.get("race", "Unknown")
        element = monster.get("type", "Unknown")
        element_power = monster.get("element_power", 1)
        
        gif = monster.get("gif", "Unknown")
        
        atb = monster.get("main_atb", {})
        atb_str = ", ".join([f"{k.upper()}: {v}" for k, v in atb.items()])
        
        stats = monster.get("main_stats", {})
        stats_str = ", ".join([f"{k}: {v}" for k, v in stats.items()])
        
        elem_dmg = monster.get("elementalDamage", {})
        elem_dmg_str = ", ".join([f"{k}: {v}%" for k, v in elem_dmg.items()])
        
        skills = monster.get("skills", {})
        modes = ", ".join(skills.get("mode", [])) if skills.get("mode") else "None"
        spells = ", ".join([f"{s.get('name')} (Lv.{s.get('level')})" for s in skills.get("spell", [])]) if skills.get("spell") else "None"
        
        drops = monster.get("drops", [])
        drop_strs = [f"{d.get('name', 'Unknown')} ({d.get('rate', 0)}%)" for d in drops]
        drop_info = ", ".join(drop_strs) if drop_strs else "None"
        
        maps = monster.get("maps", [])
        map_strs = [f"{m.get('name', 'Unknown')} {m.get('number', '')} ({m.get('amount', 0)}x {m.get('frequency', '')})".strip() for m in maps]
        map_info = ", ".join(map_strs) if map_strs else "None"
        
        # Create a rich text representation of the monster
        text_content = (
            f"Monster Name: {name} (ID: {monster_id}).\n"
            f"Attributes: Size: {size}, Race: {race}, Element: {element} (Level {element_power}).\n"
            f"Main Attributes: {atb_str}\n"
            f"Main Stats: {stats_str}\n"
            f"Elemental Damage Taken: {elem_dmg_str}\n"
            f"Skills - Modes: {modes}, Spells: {spells}\n"
            f"Drops: {drop_info}.\n"
            f"Found in Maps: {map_info}.\n"
            f"Image URL: {gif}"
        )
        
        metadata = {
            "monster_id": monster_id,
            "name": name,
            "race": race,
            "element": element,
            "level": str(stats.get("level", "Unknown"))
        }
        
        documents.append(Document(page_content=text_content, metadata=metadata))
        
    return documents

def get_vectorstore(documents):
    persist_directory = "./chroma_db_v2"
    # Using a free, local embedding model
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    if os.path.exists(persist_directory):
        print("Loading existing Chroma database...")
        vectorstore = Chroma(persist_directory=persist_directory, embedding_function=embeddings)
    else:
        print(f"Creating new Chroma database with {len(documents)} documents...")
        vectorstore = Chroma.from_documents(
            documents=documents,
            embedding=embeddings,
            persist_directory=persist_directory
        )
    return vectorstore

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def setup_rag_chain(vectorstore):
    llm = ChatAnthropic(model="claude-opus-4-7")
    retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
    
    system_prompt = (
        "You are an assistant for answering questions about Ragnarok Online monsters. "
        "Use the following pieces of retrieved context to answer the question. "
        "If you don't know the answer, say that you don't know. "
        "Keep the answer concise and helpful.\n\n"
        "CRITICAL INSTRUCTION: Whenever you mention ANY monster in your response, you MUST ALWAYS display its image using markdown syntax: ![Monster Name](Image URL). Do not skip this for any monster you mention.\n\n"
        "{context}"
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{input}"),
    ])
    
    rag_chain = (
        {"context": retriever | format_docs, "input": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    return rag_chain

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Query the Ragnarok Monster RAG system")
    parser.add_argument("query", type=str, nargs="?", help="The question to ask the RAG system")
    args = parser.parse_args()
    
    # Load and format the data
    documents = load_and_format_data("monsters.json")
    
    # Initialize the vector store
    vectorstore = get_vectorstore(documents)
    
    # Setup the chain
    rag_chain = setup_rag_chain(vectorstore)
    
    if args.query:
        print(f"\nQuestion: {args.query}")
        response = rag_chain.invoke(args.query)
        print(f"Answer: {response}")
    else:
        print("\nRAG System Ready! Try running: python rag_app.py \"What monsters drop empty bottle?\"")
