import pandas as pd
from langgraph.graph import StateGraph, END

from app.agent.state import AgentState
from app.agent.nodes import planner_node, observer_node, make_executor_node, reporter_node

def route_after_observer(state: AgentState) -> str:
    if state["is_complete"]:
        return "end"
    return "planner"

def build_agent_graph(df: pd.DataFrame):
    executor_node = make_executor_node(df)

    graph = StateGraph(AgentState)

    graph.add_node("planner", planner_node)
    graph.add_node("executor", executor_node)
    graph.add_node("observer", observer_node)
    graph.add_node("reporter", reporter_node)

    graph.set_entry_point("planner")

    graph.add_edge("planner", "executor")
    graph.add_edge("executor", "observer")

    graph.add_conditional_edges(
        "observer",
        route_after_observer,
        {
            "planner": "planner",
            "end": "reporter"
        }
    )

    graph.add_edge("reporter", END)
    return graph.compile()