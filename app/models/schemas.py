from pydantic import BaseModel
from typing import List, Dict

class AnalysisResponse(BaseModel):
    final_report: str
    iterations_used: int
    code_history: List[Dict]