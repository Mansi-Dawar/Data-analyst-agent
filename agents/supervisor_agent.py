# def supervisor(question):
#     question = question.lower().strip()
#    #empty question

#     if not question:
#         return "general"

#     # general conversation
#     greetings = [
#         "hello",
#         "hi",
#         "hey",
#         "good morning",
#         "good afternoon",
#         "thank you"
#     ]

#     if question in greetings:
#         return "general"

#     # web/research related questions
#     if(
#         "why" in question
#         or "latest" in question
#         or "market" in question
#         or "research" in question
#         or "web" in question
#     ):
#         return "research"

#     # summary question
#     elif (
#         "summary" in question
#         or "summarize" in question
#         or "overview" in question
#         or "insights" in question
#     ):
#         return "summary"
#     # default -> data analysis

#     return "analysis"
#     # The following code is unreachable and should be removed




import os
from dotenv import load_dotenv
from groq import Groq
 
load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
 
def supervisor(question):
    question = question.strip()
 
    # Keep the cheap, instant checks first — no need to call an LLM for these
    if not question:
        return "general"
 
    greetings = ["hello", "hi", "hey", "good morning", "good afternoon", "thank you"]
    if question.lower() in greetings:
        return "general"
 
    # Everything else goes to the LLM for intent classification
    prompt = f"""
Classify the user's question into exactly ONE of these categories:
 
- analysis: questions about calculations, numbers, or stats FROM the uploaded dataset (e.g. totals, averages, comparisons within the data)
- summary: questions asking for an overview, summary, or key insights about the dataset
- research: questions needing external/real-time information NOT contained in the dataset (e.g. market trends, news, definitions, current events)
- general: greetings or small talk
 
Question: "{question}"
 
Respond with ONLY one word: analysis, summary, research, or general.
"""
 
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
 
    route = response.choices[0].message.content.strip().lower()
 
    # Safety net: if the LLM returns something unexpected, fall back to analysis
    valid_routes = ["analysis", "summary", "research", "general"]
    return route if route in valid_routes else "analysis"
 