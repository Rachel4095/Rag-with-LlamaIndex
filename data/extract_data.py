import os
import json
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from llama_index.core import SimpleDirectoryReader
from llama_index.llms.cohere import Cohere
from llama_index.core.program import LLMTextCompletionProgram


load_dotenv(dotenv_path="../.env")



class Decision(BaseModel):
    id: str
    title: str = Field(description="Short title of the technical decision")
    summary: str = Field(description="Detailed summary of what was decided")
    tags: List[str]
    observed_at: str = Field(description="ISO date when this was documented")

class Rule(BaseModel):
    id: str
    rule_text: str = Field(description="The mandatory rule or instruction")
    scope: str = Field(description="The area this rule applies to (e.g., UI, Backend, Security)")
    observed_at: str

class Warning(BaseModel):
    id: str
    area: str
    message: str = Field(description="The specific warning or sensitive notice")
    severity: str = Field(description="High, Medium, or Low")
    observed_at: str

class ProjectKnowledge(BaseModel):
    """The root container for all extracted project data"""
    decisions: List[Decision]
    rules: List[Rule]
    warnings: List[Warning]


def run_extraction():
    llm = Cohere(api_key=os.getenv("COHERE_API_KEY"), model="command-r-08-2024")
    
    
    reader = SimpleDirectoryReader(input_dir="../docs", recursive=True)
    documents = reader.load_data()
    all_text = "\n\n".join([doc.text for doc in documents])

 
    program = LLMTextCompletionProgram.from_defaults(
        output_cls=ProjectKnowledge,
        prompt_template_str="Extract technical decisions, rules, and warnings from the text:\n{text}",
        llm=llm
    )

    print("⏳ Extracting structured data... this may take a moment.")
    output = program(text=all_text)
    
    
    with open("structured_project_data.json", "w", encoding="utf-8") as f:
        json.dump(output.dict(), f, indent=2, ensure_ascii=False)
    
    print("✅ Extraction complete! File saved: structured_project_data.json")

if __name__ == "__main__":
    run_extraction()