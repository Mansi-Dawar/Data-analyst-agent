from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
 
from graph.state import AgentState
from graph.nodes import (
    supervisor_node,
    analyst_node,
    summary_node,
    research_node,
    reviewer_node,
    general_node,
)
 
# Memory
memory = MemorySaver()
 
workflow = StateGraph(AgentState)
 
workflow.add_node("supervisor", supervisor_node)
workflow.add_node("analyst", analyst_node)
workflow.add_node("summary", summary_node)
workflow.add_node("research", research_node)
workflow.add_node("reviewer", reviewer_node)
workflow.add_node("general", general_node)
 
workflow.add_edge(START, "supervisor")
 
workflow.add_conditional_edges(
    "supervisor",
    lambda state: state["route"],
    {
        "analysis": "analyst",
        "summary": "summary",
        "research": "research",
        "general": "general",
    },
)
 
workflow.add_edge("analyst", "reviewer")
workflow.add_edge("summary", "reviewer")
workflow.add_edge("research", "reviewer")
workflow.add_edge("general", "reviewer")
 
workflow.add_edge("reviewer", END)
 
# Compile with Memory
graph = workflow.compile(checkpointer=memory)