import os
import json
from typing import List, Union, Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from llama_index.core.workflow import Workflow, step, Context, Event, StartEvent, StopEvent
from llama_index.core import VectorStoreIndex, get_response_synthesizer
from llama_index.core.schema import NodeWithScore, TextNode
from llama_index.llms.cohere import Cohere
from llama_index.vector_stores.pinecone import PineconeVectorStore
from pinecone import Pinecone
import gradio as gr

load_dotenv()

# --- 1. Events ---

class RouteEvent(Event):
    """Decides the path: 'structured' or 'semantic'"""
    routing_decision: Literal["structured", "semantic"]
    query: str

class RetrievalEvent(Event):
    nodes: List[NodeWithScore]
    query: str

class ErrorEvent(Event):
    message: str

# --- 2. Workflow with Routing Logic ---

class AdvancedRAGWorkflow(Workflow):
    
    @step
    async def route_query(self, ctx: Context, ev: StartEvent) -> RouteEvent:
        query = ev.get("query")
        llm = Cohere(api_key=os.getenv("COHERE_API_KEY"), model="command-r-08-2024")
        
        # הנחיה ל-LLM להחליט על סוג החיפוש
        router_prompt = (
            f"Given the user query: '{query}', decide if it requires:\n"
            "1. 'structured': For lists, counts, specific rules, warnings, or technical decisions.\n"
            "2. 'semantic': For general explanations, concepts, or 'how-to' questions.\n"
            "Answer with only one word: 'structured' or 'semantic'."
        )
        
        response = await llm.acomplete(router_prompt)
        decision = response.text.strip().lower()
        
        # הגנה מפני תשובות לא צפויות
        if "structured" in decision:
            final_decision = "structured"
        else:
            final_decision = "semantic"
            
        print(f"DEBUG: Router decided on: {final_decision}")
        return RouteEvent(routing_decision=final_decision, query=query)

    @step
    async def retrieve_semantic(self, ctx: Context, ev: RouteEvent) -> RetrievalEvent | ErrorEvent:
        if ev.routing_decision != "semantic":
            return None # Skip this step

        print(f"🔍 Path: Semantic Search in Pinecone...")
        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        index = pc.Index("rag")
        vector_store = PineconeVectorStore(pinecone_index=index)
        vec_index = VectorStoreIndex.from_vector_store(vector_store)
        
        retriever = vec_index.as_retriever(similarity_top_k=3)
        nodes = retriever.retrieve(ev.query)
        
        if not nodes or nodes[0].score < 0.35:
            return ErrorEvent(message="No relevant documentation found for this topic.")
            
        return RetrievalEvent(nodes=nodes, query=ev.query)

    @step
    async def retrieve_structured(self, ctx: Context, ev: RouteEvent) -> RetrievalEvent | ErrorEvent:
        if ev.routing_decision != "structured":
            return None # Skip this step

        print(f"📊 Path: Structured Extraction from JSON...")
        
        # טעינת קובץ ה-JSON שייצרנו בשלב הקודם
        try:
            with open("data/structured_project_data.json", "r", encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return ErrorEvent(message="Structured data file not found. Please run extraction first.")

        llm = Cohere(api_key=os.getenv("COHERE_API_KEY"), model="command-r-08-2024")
        
        # בקשה מה-LLM לשלוף את הפריטים הרלוונטיים מה-JSON
        extraction_prompt = (
            f"Context (JSON Data): {json.dumps(data)}\n"
            f"User Query: {ev.query}\n"
            "Extract only the items from the JSON that answer the query. "
            "Return them as a clear, readable text list."
        )
        
        response = await llm.acomplete(extraction_prompt)
        
        # המרת התשובה של ה-LLM ל-"Node" כדי שנוכל להשתמש באותו Synthesizer
        node = NodeWithScore(node=TextNode(text=response.text), score=1.0)
        
        return RetrievalEvent(nodes=[node], query=ev.query)

    @step
    async def synthesize(self, ctx: Context, ev: RetrievalEvent) -> StopEvent:
        print("✍️ Synthesizing final response...")
        llm = Cohere(api_key=os.getenv("COHERE_API_KEY"), model="command-r-08-2024")
        summarizer = get_response_synthesizer(response_mode="compact", llm=llm)
        
        response = summarizer.synthesize(query=ev.query, nodes=ev.nodes)
        
        return StopEvent(result={"answer": str(response)})

    @step
    async def handle_error(self, ctx: Context, ev: ErrorEvent) -> StopEvent:
        return StopEvent(result={"answer": f"⚠️ {ev.message}"})

# --- 3. UI logic remains same ---
async def chat_wrapper(message, history):
    wf = AdvancedRAGWorkflow(timeout=60)
    result = await wf.run(query=message)
    return result["answer"]

demo = gr.ChatInterface(fn=chat_wrapper, title="Smart Routing Docs Agent")

if __name__ == "__main__":
    demo.launch()