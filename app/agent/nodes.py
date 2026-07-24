import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

from app.agent.state import AgentState
from app.agent.sandbox import run_code

load_dotenv() 

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.1,
    api_key=os.getenv("GROQ_API_KEY")
)

def format_code_history(code_history: list) -> str:
    if not code_history:
        return "(No code has been run yet)"

    lines = []
    for i, entry in enumerate(code_history, start=1):
        status = "SUCCESS" if entry["success"] else "FAILED"
        lines.append(
            f"Attempt {i} [{status}]:\nCode:\n{entry['code']}\nResult:\n{entry['result']}\n"
        )
    return "\n".join(lines)

def planner_node(state: AgentState) -> dict:
    prompt = f"""You are a data analyst planning the NEXT single step of analysis.
 
User's question: {state['user_question']}
 
Dataset schema:
{state['dataset_schema']}
 
What has been tried so far:
{format_code_history(state['code_history'])}
 
Write ONE short, focused piece of pandas code (using the variable `df`)
that gets us closer to answering the user's question. Always use print()
to display results - output is only captured through print statements.
 
If a previous attempt failed, fix that specific issue this time.
If enough evidence has already been gathered, write code that produces
a final clarifying number/table rather than repeating past steps.
 
Respond with ONLY the Python code, no explanations, no markdown fences.
"""

    response = llm.invoke(prompt)
    code = response.content.strip()

    code = code.replace("```python", "").replace("```", "").strip()

    return {"current_code": code}

def make_executor_node(df):
    
    def executor_node(state: AgentState) -> dict:
        """
        Runs `current_code` against the dataset in the sandbox, and
        appends the outcome to code_history.
        """
        result = run_code(state["current_code"], df)
 
        history_entry = {
            "code": state["current_code"],
            "result": result["output"],
            "success": result["success"],
        }
 
        updated_history = state["code_history"] + [history_entry]
 
        return {
            "current_result": result["output"],
            "code_history": updated_history,
        }
 
    return executor_node

def observer_node(state: AgentState) -> dict:
    new_iterations = state["iterations"] + 1

    if new_iterations >= state["max_iterations"]:
        return {"iterations": new_iterations, "is_complete": True}

    prompt = f"""You are reviewing whether a data analysis question has been
sufficiently answered by the evidence gathered so far.
 
User's question: {state['user_question']}
 
Evidence gathered so far:
{format_code_history(state['code_history'])}
 
Has the question been answered with real, concrete evidence (actual
numbers/values from the code output, not assumptions)?
 
Respond with ONLY one word: YES or NO."""

    response = llm.invoke(prompt)
    decision = response.content.strip().upper()

    is_complete = decision.startswith("YES")

    return {"iterations": new_iterations, "is_complete": is_complete}

def reporter_node(state: AgentState) -> dict:
    prompt = f"""You are a data analyst writing a final summary for a
non-technical reader.
 
User's question: {state['user_question']}
 
Full investigation log (code tried and results found):
{format_code_history(state['code_history'])}
 
Write a clear, concise final answer to the user's question, based only
on the real evidence above. Use plain language, mention the concrete
numbers found, and do not reference "code" or "attempts" - write it as
a finished analysis, not a debugging log.
"""

    response = llm.invoke(prompt)
    report = response.content.strip()

    return {"final_report": report}