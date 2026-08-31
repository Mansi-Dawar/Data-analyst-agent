from graph.state import AgentState
import pandas as pd
 
from agents.data_analyst import analyze_data
from agents.summary_agent import generate_summary
from agents.research_agent import web_search
from agents.reviewer_agent import review_answer
from agents.supervisor_agent import supervisor
 
# ---------------- SUPERVISOR ----------------
def supervisor_node(state: AgentState):
    route = supervisor(state["question"])
    return {"route": route}
 
# ---------------- ANALYST ----------------
def analyst_node(state: AgentState):
    df = pd.DataFrame(state["dataframe"])
    question = state["question"].lower()
    history = state.get("chat_history", [])
 
    if "total revenue" in question:
        answer = f"💰 Total Revenue is ₹{df['Revenue'].sum():,.0f}"
 
    elif "highest revenue" in question:
        month = df.groupby("Month")["Revenue"].sum().idxmax()
        answer = f"📈 {month} has the highest revenue."
 
    elif "previous question" in question or "what did i ask" in question:
        if history:
            answer = f"🧠 Your previous question was: {history[-1]['question']}"
        else:
            answer = "This is your first question."
 
    else:
        result = analyze_data(df)
        answer = (
            f"The dataset has {result['rows']} rows and "
            f"{result['columns']} columns."
        )
 
    return {"analysis": answer}
 
# ---------------- SUMMARY ----------------
def summary_node(state: AgentState):
    df = pd.DataFrame(state["dataframe"])
    summary = generate_summary(df)
    return {"summary": summary}
 
# ---------------- RESEARCH ----------------
def research_node(state: AgentState):
    results = web_search(state["question"])
 
    if results:
        text = results[0]["body"]
    else:
        text = "No research results found."
 
    return {"research": text}
 
# ---------------- REVIEWER ----------------
def reviewer_node(state: AgentState):
    answer = (
        state.get("summary")
        or state.get("analysis")
        or state.get("research")
    )
 
    final = review_answer(answer)
    return {"final_answer": final}


#   ---------------------------- GENERAL ----------------------------
def general_node(state: AgentState):
    question = state["question"].lower()
    if "hello" in question or "hi" in question or "hey" in question:
        answer = "Hello I am Your personal AI Assistant. How can I help you today?"
    elif "thank you" in question or "thanks" in question:
        answer = "You're welcome! If you have any more questions or need assistance, feel free to ask."
    else:
        answer = "I can help you with data analysis, summaries, research, and more. Please ask a specific question or provide a dataset for analysis."

    return {"general": answer}
 