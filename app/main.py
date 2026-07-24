import os
import shutil
import uuid

from fastapi import FastAPI, UploadFile, File, Form, HTTPException

from app.utils.data_loader import load_dataset, build_schema_description
from app.agent.graph import build_agent_graph
from app.models.schemas import AnalysisResponse

app = FastAPI(title="Autonomous Data Analysis Agent")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze(
    file: UploadFile = File(...),
    question: str = Form(...),
    max_iterations: int = Form(5)
):
    file_ext = os.path.splitext(file.filename)[1]
    temp_filename = f"{uuid.uuid4().hex}{file_ext}"
    temp_path = os.path.join(UPLOAD_DIR, temp_filename)

    try:
        with open(temp_path, "wb") as f:
            shutil.copyfileobj(file.file, f)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Could not save uploaded file: {e}")

    try:
        df = load_dataset(temp_path)
        schema = build_schema_description(df)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    agent = build_agent_graph(df)

    initial_state = {
        "user_question": question,
        "dataset_schema": schema,
        "plan": "",
        "code_history": [],
        "current_code": "",
        "current_result": "",
        "iterations": 0,
        "max_iterations": max_iterations,
        "is_complete": False,
        "final_report": None
    }

    result = agent.invoke(initial_state)

    return AnalysisResponse(
        final_report=result["final_report"],
        iterations_used=result["iterations"],
        code_history=result["code_history"]
    )

@app.get("/")
async def root():
    return {"status": "Autonomous Data Analysis Agent is running"}