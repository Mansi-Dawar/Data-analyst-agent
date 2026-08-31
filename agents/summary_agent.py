import os
import pandas as pd
from dotenv import load_dotenv
from groq import Groq
 
load_dotenv()
 
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
 
def generate_summary(data):
 
    # CSV / Excel (Pandas DataFrame)
    if isinstance(data, pd.DataFrame):
        preview = data.head(10).to_string(index=False)
 
        prompt = f"""
        You are a Data Analyst.
        Analyze this dataset preview and write a short business summary.
 
        Dataset:
        {preview}
        """
 
    # PDF (Extracted text)
    elif isinstance(data, str):
        prompt = f"""
        You are a Business Analyst.
 
        Read the following PDF content and generate:
        1. Short Summary
        2. Key Insights
        3. Recommendations
 
        PDF Content:
        {data[:4000]}
        """
 
    else:
        return "Unsupported input type."
 
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}]
    )
 
    return response.choices[0].message.content
 