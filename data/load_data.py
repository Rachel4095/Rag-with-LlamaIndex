import os
from dotenv import load_dotenv
from pinecone import Pinecone
from llama_index.core import SimpleDirectoryReader, VectorStoreIndex, StorageContext, Settings
from llama_index.core.node_parser import MarkdownNodeParser
from llama_index.embeddings.cohere import CohereEmbedding
from llama_index.vector_stores.pinecone import PineconeVectorStore

# Load environment variables from the root directory
load_dotenv(dotenv_path="../.env")

def run_indexing_pipeline():
    print("--- Phase 1: Loading Documents ---")
    
    # Paths are relative to the 'data' folder
    copilot_docs = SimpleDirectoryReader(input_dir="../docs/copilot", required_exts=[".md"]).load_data()
    for doc in copilot_docs: doc.metadata["tool"] = "github_copilot"

    cursor_docs = SimpleDirectoryReader(input_dir="../docs/cursor-docs", required_exts=[".md"]).load_data()
    for doc in cursor_docs: doc.metadata["tool"] = "cursor"

    all_docs = copilot_docs + cursor_docs
    print(f"Total documents loaded: {len(all_docs)}")

    print("\n--- Phase 2: Chunking ---")
    parser = MarkdownNodeParser()
    nodes = parser.get_nodes_from_documents(all_docs)
    print(f"Created {len(nodes)} nodes.")

    print("\n--- Phase 3: Embedding & Indexing ---")
    # Setting up Cohere
    Settings.embed_model = CohereEmbedding(
        api_key=os.getenv("COHERE_API_KEY"),
        model_name="embed-multilingual-v3.0",
        input_type="search_document"
    )

    # Connecting to Pinecone
    pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
    
    
    index_name = "rag" 
    pinecone_index = pc.Index(index_name)

    # Setting up Vector Store
    vector_store = PineconeVectorStore(pinecone_index=pinecone_index)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    # This creates the embeddings and uploads them to Pinecone
    index = VectorStoreIndex(nodes, storage_context=storage_context, show_progress=True)

    print("\n✅ Success! All data is indexed and stored in Pinecone.")

if __name__ == "__main__":
    run_indexing_pipeline()