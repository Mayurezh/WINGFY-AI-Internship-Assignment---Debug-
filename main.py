from fastapi import FastAPI, File, UploadFile, Form, HTTPException
import os
import uuid
import asyncio

from crewai import Crew, Process
from agents import financial_analyst
# Import the Task under an alias to avoid name collision with the API route
from task import analyze_financial_document as analyze_task
from tools import FinancialDocumentTool
import analysis

app = FastAPI(title="Financial Document Analyzer")

def run_crew(query: str, file_path: str = "data/sample.pdf"):
    """To run the whole crew"""
    # If no LLM is configured on the agent, run a safe mock analysis locally
    if getattr(financial_analyst, 'llm', None) is None:
        # Read document text (FinancialDocumentTool.read_data_tool is async)
        try:
            doc_text = asyncio.run(FinancialDocumentTool.read_data_tool(file_path))
        except Exception:
            doc_text = ""

        return analysis.analyze_document_text(doc_text, query)

    # Otherwise use the real Crew orchestration
    financial_crew = Crew(
        agents=[financial_analyst],
        tasks=[analyze_task],
        process=Process.sequential,
    )

    # Pass file_path into the kickoff context so tasks/tools can access it
    result = financial_crew.kickoff({'query': query, 'file_path': file_path})
    return result

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Financial Document Analyzer API is running"}

@app.post("/analyze")
async def analyze_document_route(
    file: UploadFile = File(...),
    query: str = Form(default="Analyze this financial document for investment insights")
):
    """Analyze financial document and provide comprehensive investment recommendations"""
    
    file_id = str(uuid.uuid4())
    file_path = f"data/financial_document_{file_id}.pdf"
    
    try:
        # Ensure data directory exists
        os.makedirs("data", exist_ok=True)
        
        # Save uploaded file
        with open(file_path, "wb") as f:
            content = await file.read()
            f.write(content)
        
        # Validate query
        if query=="" or query is None:
            query = "Analyze this financial document for investment insights"

        # Process the financial document with all analysts. run_crew may be blocking,
        # so run it in a thread to avoid blocking the event loop.
        response = await asyncio.to_thread(run_crew, query.strip(), file_path)

        return {
            "status": "success",
            "query": query,
            "analysis": str(response),
            "file_processed": file.filename
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing financial document: {str(e)}")
    
    finally:
        # Clean up uploaded file
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except:
                pass  # Ignore cleanup errors

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)