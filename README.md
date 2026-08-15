# Agentic RAG Chatbot with LlamaIndex

An intelligent, agentic **Retrieval-Augmented Generation (RAG)** chatbot built with **LlamaIndex Workflows**, **Cohere**, and **Pinecone**. The agent answers questions about a React project's architecture, coding rules, and sensitive warnings by intelligently routing each query to the most appropriate data source.

---

## Purpose

This project demonstrates an **agentic RAG pipeline** that goes beyond simple vector search. Instead of always querying a vector database, the agent first **classifies the incoming question** and then routes it to the best retrieval strategy:

| Query Type | Route | Data Source |
|---|---|---|
| Concept explanations, "how does X work" | Semantic Search | Pinecone vector store (markdown docs) |
| Lists, rules, specific facts | Structured Search | Local JSON (`structured_project_data.json`) |

The chatbot is served via a **Gradio** web UI, and every workflow execution is visualized as an interactive HTML graph.

---

## Architecture

```
User Question
      │
      ▼
 ┌─────────────┐
 │ route_query │  ← Cohere LLM classifies the query
 └──────┬──────┘
        │
   ┌────┴────┐
   │         │
   ▼         ▼
Semantic   Structured
 Search     Search
(Pinecone) (JSON file)
   │         │
   └────┬────┘
        ▼
   ┌──────────┐
   │synthesize│  ← Cohere LLM generates the final answer
   └──────────┘
        │
        ▼
   Final Answer
```

---

## Project Structure

```
├── chat.py                        # Main app — workflow definition + Gradio UI
├── workflow_chat.py               # Alternative workflow chat runner
├── data/
│   ├── load_data.py               # Indexes docs into Pinecone (run once)
│   ├── extract_data.py            # Extracts structured data from docs into JSON
│   └── structured_project_data.json  # Pre-extracted structured knowledge base
├── docs/
│   ├── copilot/                   # GitHub Copilot project docs (markdown)
│   └── cursor-docs/               # Cursor IDE project docs (markdown)
├── lib/                           # Frontend visualization libraries
├── rag_workflow.html              # Auto-generated workflow diagram
├── .env                           # API keys (never commit this)
└── README.md
```

---

## Prerequisites

- Python 3.10+
- A [Cohere](https://cohere.com/) API key
- A [Pinecone](https://www.pinecone.io/) account with an index named `rag` (dimension: 1024, metric: cosine)

---

## Setup & Running

### 1. Install dependencies

```bash
pip install llama-index llama-index-llms-cohere llama-index-embeddings-cohere \
            llama-index-vector-stores-pinecone pinecone-client gradio python-dotenv
```

### 2. Configure environment variables

Create a `.env` file in the project root:

```env
COHERE_API_KEY=your_cohere_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
```

### 3. Index the documents into Pinecone (run once)

This step reads the markdown docs, creates embeddings via Cohere, and uploads them to Pinecone:

```bash
cd data
python load_data.py
```

### 4. (Optional) Extract structured data from docs

Re-generates `structured_project_data.json` using Cohere's LLM:

```bash
cd data
python extract_data.py
```

### 5. Launch the chatbot

```bash
python chat.py
```

Open [http://localhost:7860](http://localhost:7860) in your browser to start chatting.

---

## Workflow Visualization

After launching, two HTML files are created:

- **`rag_workflow.html`** — full map of all possible workflow paths (generated at startup)
- **`last_execution.html`** — trace of the most recent query execution

Open either file in a browser to see an interactive graph of the agent's decision flow.

---

## Example Questions

### Architecture & Decisions
- *"Why was React 18 chosen for this project?"*
- *"What build tool does the project use and why?"*
- *"Why is localStorage used instead of a database?"*

### Rules & Constraints
- *"What are all the mandatory coding rules in this project?"*
- *"What rule applies to the deletion flow?"*
- *"What rules exist around amount input validation?"*

### Warnings & Sensitive Areas
- *"What are the high-severity warnings I should be aware of?"*
- *"Why is it dangerous to rename the localStorage key?"*
- *"What happens if I change the currency formatting locale?"*

### Comparisons
- *"What do GitHub Copilot and Cursor docs say about state management?"*
- *"How does the Copilot setup guide describe the project structure?"*

### General Concepts
- *"How does the `useLocalStorage` hook work?"*
- *"What ID generation strategy is used and why?"*
- *"Explain the currency formatting approach in this project."*

---

## Tech Stack

| Component | Technology |
|---|---|
| Workflow Engine | LlamaIndex Workflows |
| LLM | Cohere `command-r-08-2024` |
| Embeddings | Cohere `embed-multilingual-v3.0` |
| Vector Store | Pinecone |
| UI | Gradio |
| Data Extraction | Pydantic + LLMTextCompletionProgram |
