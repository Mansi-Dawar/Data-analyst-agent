from typing import TypedDict
import pandas as pd
 
class AgentState(TypedDict):
    question: str
    dataframe: list
    chat_history: list
    route: str
    analysis: str
    research: str
    summary: str
    final_answer: str
    general: str
    