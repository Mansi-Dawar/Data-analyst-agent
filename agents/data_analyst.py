def analyze_data(df):
    summary = {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "missing_values": df.isnull().sum().sum(),
        "column_names": list(df.columns)
    }
 
    numeric_cols = df.select_dtypes(include="number").columns
 
    if len(numeric_cols) > 0:
        summary["statistics"] = df[numeric_cols].describe()
 
    return summary