from typing import TypedDict, List, Dict, Optional

class AgentState(TypedDict):
    user_question: str
    dataset_schema: str
    plan: str
    code_history: List[Dict]
    current_code: str
    current_result: str
    iterations: int
    max_iterations: int
    is_complete: bool
    final_report: Optional[str]