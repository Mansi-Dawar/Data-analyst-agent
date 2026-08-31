from graph.workflow import graph
import pandas as pd
 
df = pd.read_csv("data/sales.csv")
 
result = graph.invoke({
    "question": "Summarize this dataset",
    "dataframe": df
})
 
print(result["final_answer"])