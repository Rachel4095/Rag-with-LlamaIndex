import os
import json
from typing import List, Union, Literal
from pathlib import Path
from dotenv import load_dotenv

# LlamaIndex & Workflow Imports
from llama_index.core.workflow import Workflow, step, Context, Event, StartEvent, StopEvent
from llama_index.core import VectorStoreIndex, get_response_synthesizer, PromptTemplate
from llama_index.core.schema import NodeWithScore, TextNode
from llama_index.llms.cohere import Cohere
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.vector_stores.pinecone import PineconeVectorStore
from llama_index.utils.workflow import draw_all_possible_flows, draw_most_recent_execution

# External Tools
from pinecone import Pinecone
import gradio as gr

# 1. Setup & Configuration
load_dotenv()

# Define global models
EMBED_MODEL = CohereEmbedding(api_key=os.getenv("COHERE_API_KEY"), model_name="embed-multilingual-v3.0")
LLM = Cohere(api_key=os.getenv("COHERE_API_KEY"), model="command-r-08-2024")

# --- 2. Event Definitions ---

class SemanticSearchEvent(Event):
    """Triggered for general explanations or concept-based queries."""
    query: str

class StructuredSearchEvent(Event):
    """Triggered for lists, specific rules, or fact-based queries."""
    query: str

class RetrievalEvent(Event):
    """Carries retrieved context nodes to the synthesis step."""
    nodes: List[NodeWithScore]
    query: str

class WorkflowErrorEvent(Event):
    """Handles errors like missing data or low relevance scores."""
    message: str

# --- 3. Workflow Implementation ---

class RAGWorkflow(Workflow):
    
    @step
    async def route_query(self, ctx: Context, ev: StartEvent) -> SemanticSearchEvent | StructuredSearchEvent:
        """Step 1: Router. Decides between structured data or semantic search."""
        query = ev.get("query")
        
        router_prompt = (
            f"Analyze this query: '{query}'\n"
            "Decide the best path: 'structured' (for lists/facts) or 'semantic' (for explanations).\n"
            "Respond ONLY with one word: 'structured' or 'semantic'."
        )
        
        # FIX: Wrapped the string in PromptTemplate to satisfy Pydantic validation
        response = await LLM.apredict(PromptTemplate(router_prompt))
        decision = response.strip().lower()
        
        if "structured" in decision:
            return StructuredSearchEvent(query=query)
        return SemanticSearchEvent(query=query)

    @step
    async def retrieve_semantic(self, ctx: Context, ev: SemanticSearchEvent) -> RetrievalEvent | WorkflowErrorEvent:
        """Step 2a: Pinecone Vector Search path."""
        print("🔍 Path: Semantic Search")
        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        index = pc.Index("rag")
        vector_store = PineconeVectorStore(pinecone_index=index)
        vec_index = VectorStoreIndex.from_vector_store(vector_store, embed_model=EMBED_MODEL)
        
        nodes = vec_index.as_retriever(similarity_top_k=3).retrieve(ev.query)
        
        if not nodes or nodes[0].score < 0.35:
            return WorkflowErrorEvent(message="No relevant documentation found for this topic.")
            
        return RetrievalEvent(nodes=nodes, query=ev.query)

    @step
    async def retrieve_structured(self, ctx: Context, ev: StructuredSearchEvent) -> RetrievalEvent | WorkflowErrorEvent:
        """Step 2b: Local JSON Extraction path."""
        print("📊 Path: Structured Search")
        json_path = "data/structured_project_data.json"
        
        if not os.path.exists(json_path):
            return WorkflowErrorEvent(message="The structured JSON data file is missing.")

        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        prompt_str = f"Using this project data: {json.dumps(data)}\nAnswer the question: {ev.query}"
        
        # FIX: Wrapped the string in PromptTemplate here as well
        response = await LLM.apredict(PromptTemplate(prompt_str))
        
        node = NodeWithScore(node=TextNode(text=response), score=1.0)
        return RetrievalEvent(nodes=[node], query=ev.query)

    @step
    async def synthesize(self, ctx: Context, ev: RetrievalEvent) -> StopEvent:
        """Step 3: Final Response Generation."""
        print("✍️ Step: Synthesizing Final Answer")
        summarizer = get_response_synthesizer(response_mode="compact", llm=LLM)
        response = summarizer.synthesize(query=ev.query, nodes=ev.nodes)
        return StopEvent(result=str(response))

    @step
    async def error_handler(self, ctx: Context, ev: WorkflowErrorEvent) -> StopEvent:
        """Step 4: Error Consumer for workflow safety."""
        print(f"⚠️ Error handled: {ev.message}")
        return StopEvent(result=f"I encountered an issue: {ev.message}")

# --- 4. Initialization ---

rag_wf = RAGWorkflow(timeout=120)

# Generate the global map of the workflow steps
draw_all_possible_flows(
    rag_wf, 
    filename=str(Path("rag_workflow.html").resolve())
)

# --- 5. UI Implementation ---

async def chat_interface(message, history):
    handler = rag_wf.run(query=message)
    result = await handler
    
    draw_most_recent_execution(
        handler, 
        filename="last_execution.html"
    )
    
    return str(result)

demo = gr.ChatInterface(
    fn=chat_interface, 
    title="Agentic Docs Chatbot",
    description="Intelligent RAG with Workflow visualization."
)

if __name__ == "__main__":
    demo.launch()