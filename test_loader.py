from app.utils.data_loader import load_dataset, build_schema_description
from app.agent.graph import build_agent_graph

df = load_dataset("uploads/customers-100.csv")
schema = build_schema_description(df)

agent = build_agent_graph(df)

initial_state = {
    "user_question": "How many unique email domains are used by customers?",
    "dataset_schema": schema,
    "plan": "",
    "code_history": [],
    "current_code": "",
    "current_result": "",
    "iterations": 0,
    "max_iterations": 5,
    "is_complete": False,
    "final_report": None,
}

result = agent.invoke(initial_state)

print("=" * 50)
print("FINAL REPORT:")
print("=" * 50)
print(result["final_report"])