import os
import streamlit as st
import pandas as pd
import pdfplumber
from dotenv import load_dotenv

# Load local variables for development, then let Streamlit Cloud secrets take precedence.
load_dotenv()

try:
    for secret_name, secret_value in st.secrets.items():
        os.environ[secret_name] = str(secret_value)
except FileNotFoundError:
    pass
 
from agents.data_analyst import analyze_data
from agents.summary_agent import generate_summary
from agents.research_agent import web_search
from tools.chart_tools import revenue_chart, sales_chart
from graph.workflow import graph
 
 
# ==================================================
# PAGE CONFIGURATION
# ==================================================
 
st.set_page_config(
    page_title="Personal Data Analyst",
    page_icon="📊",
    layout="wide"
)
 
st.title("📊 Personal Data Analyst Agent")
st.write("Upload CSV, Excel or PDF and analyze it using AI.")
 
 
# ==================================================
# SESSION STATE / MEMORY
# ==================================================
 
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "token_usage" not in st.session_state:
    st.session_state.token_usage = {"input": 0, "output": 0}
 
 
# ==================================================
# FILE UPLOAD
# ==================================================
 
uploaded_file = st.file_uploader(
    "Upload File (CSV, Excel, PDF)"
)
 
 
# ==================================================
# PROCESS FILE
# ==================================================
 
if uploaded_file:
 
    # --------------------------------------------------
    # 1. FILE SIZE VALIDATION
    # --------------------------------------------------
    if uploaded_file.size == 0:
        st.warning("⚠️ The uploaded file is empty (0 bytes). Please upload a valid CSV, Excel, or PDF file.")
        st.stop()
 
    # --------------------------------------------------
    # 2. FILE TYPE / EXTENSION VALIDATION
    # --------------------------------------------------
    filename = uploaded_file.name
    if "." not in filename:
        st.warning("⚠️ The uploaded file has no extension. Please upload a .csv, .xlsx, or .pdf file.")
        st.stop()
 
    extension = filename.rsplit(".", 1)[-1].lower()
    if extension not in ["csv", "xlsx", "pdf"]:
        st.warning(f"⚠️ Unsupported file format '.{extension}'. Supported formats are CSV (.csv), Excel (.xlsx), and PDF (.pdf).")
        st.stop()
 
    df = None
 
    # --------------------------------------------------
    # 3. PARSE FILE BY EXTENSION
    # --------------------------------------------------
 
    # CSV
    if extension == "csv":
        try:
            try:
                df = pd.read_csv(uploaded_file)
            except UnicodeDecodeError:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, encoding="latin-1")
            except pd.errors.EmptyDataError:
                st.warning("⚠️ The uploaded CSV file contains no data or columns. Please upload a valid dataset.")
                st.stop()
            except pd.errors.ParserError as pe:
                st.warning(f"⚠️ The CSV file could not be parsed. Please check delimiters and formatting: {pe}")
                st.stop()
 
            st.success("✅ CSV file loaded successfully.")
 
        except Exception as e:
            st.warning(f"⚠️ Error reading CSV file: {e}")
            st.stop()
 
    # Excel
    elif extension == "xlsx":
        try:
            df = pd.read_excel(uploaded_file)
            st.success("✅ Excel file loaded successfully.")
 
        except ValueError as ve:
            st.warning(f"⚠️ Error reading Excel file (e.g. empty sheet or corrupted format): {ve}")
            st.stop()
        except Exception as e:
            st.warning(f"⚠️ Error reading Excel file: {e}")
            st.stop()
 
    # PDF
    elif extension == "pdf":
        try:
            with pdfplumber.open(uploaded_file) as pdf:
                if not pdf.pages:
                    st.warning("⚠️ The uploaded PDF has no pages.")
                    st.stop()
 
                table = None
                for page in pdf.pages:
                    extracted_table = page.extract_table()
                    if extracted_table and len(extracted_table) > 1:
                        table = extracted_table
                        break
 
            if table and len(table) > 1:
                # Sanitize column headers (handle None or empty headers)
                headers = [
                    str(col).strip() if col is not None and str(col).strip() else f"Col_{idx+1}"
                    for idx, col in enumerate(table[0])
                ]
                df = pd.DataFrame(table[1:], columns=headers)
                st.success("✅ PDF table extracted successfully.")
            elif table and len(table) == 1:
                st.warning("⚠️ The PDF table contains only header row with no data records.")
                st.stop()
            else:
                st.warning("⚠️ No structured table found in this PDF. Please ensure the PDF contains a tabular dataset.")
                st.stop()
 
        except Exception as e:
            st.warning(f"⚠️ Error reading PDF file: {e}")
            st.stop()
 
    # --------------------------------------------------
    # 4. DATAFRAME VALIDATION
    # --------------------------------------------------
    if df is None or not isinstance(df, pd.DataFrame):
        st.warning("⚠️ Could not create a valid data table from the uploaded file.")
        st.stop()
 
    # Clean whitespace from column names
    df.columns = [str(col).strip() for col in df.columns]
 
    # Check for empty dataframe
    if df.empty or df.shape[0] == 0:
        st.warning("⚠️ The uploaded dataset is empty (0 rows). Please upload a file with data.")
        st.stop()
 
    if df.shape[1] == 0:
        st.warning("⚠️ The uploaded dataset contains no columns.")
        st.stop()
 
    # Check if dataset contains only null/empty values
    if df.dropna(how="all").empty:
        st.warning("⚠️ The uploaded file contains only empty/blank values.")
        st.stop()
 
    # Convert known numeric columns
    for num_col in ["Sales", "Revenue"]:
        if num_col in df.columns:
            df[num_col] = pd.to_numeric(df[num_col], errors="coerce")
 
 
    # ==================================================
    # DATA PREVIEW
    # ==================================================
 
    st.divider()
 
    st.subheader("📋 Data Preview")
 
    st.dataframe(
        df,
        width="stretch"
    )
 
 
    # ==================================================
    # ANALYSIS
    # ==================================================
 
    try:
 
        result = analyze_data(df)
 
    except Exception as e:
 
        st.error(
            f"❌ Data analysis failed: {e}"
        )
 
        st.stop()
 
 
    # ==================================================
    # DATASET SUMMARY
    # ==================================================
 
    st.divider()
 
    st.subheader("📊 Dataset Summary")
 
    st.write(
        "Rows:",
        result.get("rows", len(df))
    )
 
    st.write(
        "Columns:",
        result.get("columns", len(df.columns))
    )
 
    st.write(
        "Column Names:",
        result.get(
            "column_names",
            list(df.columns)
        )
    )
 
 
    # ==================================================
    # MISSING VALUES
    # ==================================================
 
    st.subheader("🧹 Missing Values")
 
    missing_values = result.get(
        "missing_values",
        {}
    )
 
    st.write(missing_values)
 
 
    # ==================================================
    # STATISTICS
    # ==================================================
 
    st.subheader("📈 Statistics")
 
    statistics = result.get(
        "statistics",
        None
    )
 
    if statistics is not None:
 
        try:
 
            st.dataframe(
                statistics,
                width="stretch"
            )
 
        except Exception:
 
            st.write(statistics)
 
 
    # ==================================================
    # BUSINESS METRICS
    # ==================================================
 
    if "Revenue" in df.columns and "Sales" in df.columns:
 
        st.divider()
 
        st.subheader("💰 Business Metrics")
 
        c1, c2 = st.columns(2)
 
        with c1:
 
            valid_revenue = df["Revenue"].dropna()
            total_revenue = valid_revenue.sum() if not valid_revenue.empty else 0
            avg_revenue = valid_revenue.mean() if not valid_revenue.empty else None
 
            st.metric(
                "Total Revenue",
                f"₹ {total_revenue:,.0f}"
            )
 
            st.metric(
                "Average Revenue",
                f"₹ {avg_revenue:,.2f}" if avg_revenue is not None else "N/A"
            )
 
        with c2:
 
            valid_sales = df["Sales"].dropna()
            total_sales = valid_sales.sum() if not valid_sales.empty else 0
            avg_sales = valid_sales.mean() if not valid_sales.empty else None
 
            st.metric(
                "Total Sales",
                f"{total_sales:,.0f}"
            )
 
            st.metric(
                "Average Sales",
                f"{avg_sales:,.2f}" if avg_sales is not None else "N/A"
            )
 
 
    # ==================================================
    # CHARTS
    # ==================================================
 
    if "Revenue" in df.columns:
 
        st.divider()
 
        st.subheader("📊 Revenue by Month")
 
        try:
 
            revenue_chart(df)
 
        except Exception as e:
 
            st.warning(
                f"⚠️ Revenue chart could not be generated: {e}"
            )
 
 
    if "Sales" in df.columns:
 
        st.subheader("📈 Sales Trend")
 
        try:
 
            sales_chart(df)
 
        except Exception as e:
 
            st.warning(
                f"⚠️ Sales chart could not be generated: {e}"
            )
 
 
    # ==================================================
    # AI SUMMARY
    # ==================================================
 
    st.divider()

    st.subheader("🤖 AI Generated Summary")

    if "summary" not in st.session_state:
        st.session_state.summary = ""

    if st.button("Generate AI Summary"):

        try:

            st.session_state.summary = generate_summary(df)

            summary_input_tokens = (
                len(df.columns) * 10
                + len(str(df.head()))
            )

            st.session_state.token_usage["input"] += summary_input_tokens
            st.session_state.token_usage["output"] += len(
                st.session_state.summary.split()
            )

        except Exception as e:

            st.session_state.summary = "Summary could not be generated."

            st.error(
                f"❌ Summary generation failed: {e}"
            )

    summary = st.session_state.summary

    if summary:

        st.write(summary)
 
 
    # ==================================================
    # LANGGRAPH TRACE & OBSERVABILITY
    # ==================================================
 
    st.divider()
 
    st.subheader(
        "🔍 LangGraph Execution Trace & LangSmith Observability"
    )

    # LangSmith status indicator
    langsmith_api_key = os.getenv("LANGSMITH_API_KEY")
    langsmith_tracing = os.getenv("LANGSMITH_TRACING", "").lower() in ["true", "1"]
    langsmith_project = os.getenv("LANGSMITH_PROJECT", "personal-data-analyst")

    if langsmith_api_key and langsmith_tracing:
        st.success(f"📡 **LangSmith Observability Active** — Project: `{langsmith_project}` ([Open LangSmith Dashboard](https://smith.langchain.com))")
    else:
        st.info("💡 **LangSmith Tracing:** Configure `LANGSMITH_API_KEY` and `LANGSMITH_TRACING=true` in Streamlit Cloud Secrets to log detailed execution traces automatically.")
 
    st.markdown("""
    **Multi-Agent Workflow Stages:**
    - 🧭 **Supervisor Agent** → Evaluates user question & routes to appropriate agent
    - 📊 **Data Analyst Agent** → Executes dataset-specific metric computations
    - 📝 **Summary Agent** → Generates executive summary & insights
    - 🌐 **Research Agent** → Conducts DuckDuckGo web search when needed
    - 🛡️ **Reviewer Agent** → Validates output clarity and structure before responding
    """)
 
 
    # ==================================================
    # RESEARCH AGENT
    # ==================================================
 
    st.divider()
 
    st.subheader("🌐 Research Agent")
 
    web_query = st.text_input(
        "Search from Web",
        key="web_query"
    )
 
    if st.button("Search Web"):
 
        if not web_query.strip():
 
            st.warning(
                "Please enter a search query."
            )
 
        else:
 
            try:
 
                results = web_search(
                    web_query
                )
 
                if results:
 
                    for item in results:
 
                        st.write(
                            "###",
                            item.get(
                                "title",
                                "Result"
                            )
                        )
 
                        st.write(
                            item.get(
                                "body",
                                ""
                            )
                        )
 
                else:
 
                    st.info(
                        "No web results found."
                    )
 
            except Exception as e:
 
                st.error(
                    f"❌ Web search failed: {e}"
                )
 
 
    # ==================================================
    # LANGGRAPH MULTI-AGENT
    # ==================================================
 
    st.divider()
 
    st.subheader(
        "🧠 LangGraph Multi-Agent"
    )
 
    question = st.text_input(
        "Ask question about uploaded data",
        key="data_question"
    )
 
 
    # ==================================================
    # RUN LANGGRAPH
    # ==================================================
 
    if st.button(
        "Analyze with LangGraph",
        type="primary"
    ):
 
        if not question.strip():
 
            st.warning(
                "⚠️ Please enter a question first."
            )
 
        else:
 
            with st.spinner(
                "🤖 LangGraph agents are working..."
            ):
 
                try:
 
                    # ------------------------------------------
                    # Convert DataFrame to serializable format
                    # ------------------------------------------
 
                    serializable_data = (
                        df.to_dict(
                            orient="records"
                        )
                    )
 
 
                    # ------------------------------------------
                    # LangGraph State
                    # ------------------------------------------
 
                    state = {
 
                        "question": question,
 
                        "dataframe": serializable_data,
 
                        "chat_history":
                            st.session_state.chat_history,
 
                        "route": "",
 
                        "analysis": "",
 
                        "research": "",
 
                        "summary": "",
 
                        "final_answer": ""
                    }
 
 
                    # ------------------------------------------
                    # Invoke LangGraph
                    # ------------------------------------------
 
                    graph_result = graph.invoke(
                        state,
                        config={
                            "configurable": {
                                "thread_id": "mansi-session"
                            },
                            "metadata": {
                                "project": "personal-data-analyst",
                                "dataset_rows": len(df),
                                "dataset_cols": len(df.columns),
                                "question": question
                            },
                            "tags": ["streamlit", "multi-agent", "data-analyst"]
                        }
                    )
 
 
                    # ------------------------------------------
                    # Get Final Answer & Route
                    # ------------------------------------------
 
                    final_answer = graph_result.get(
                        "final_answer",
                        ""
                    )

                    st.session_state.token_usage["input"] += len(question.split())
                    st.session_state.token_usage["output"] += len(final_answer.split())
 
                    route = graph_result.get(
                        "route",
                        ""
                    )
 
                    route_labels = {
                        "analysis": "📊 Data Analyst Agent",
                        "summary": "📝 Summary Agent",
                        "research": "🌐 Research Agent",
                        "general": "💬 General / Greeting Handler",
                    }
 
                    route_label = route_labels.get(
                        route,
                        f"❓ Unknown Route ({route})" if route else "❓ Unknown Route"
                    )
 
 
                    # ------------------------------------------
                    # Display Final Answer
                    # ------------------------------------------
 
                    st.divider()
 
                    st.subheader(
                        "🤖 LangGraph Final Answer"
                    )
 
                    st.markdown(
                        f"**Routed to:** {route_label}"
                    )
 
                    if final_answer:
 
                        st.success(
                            final_answer
                        )
 
                    else:
 
                        st.warning(
                            "No final answer was returned by the LangGraph workflow."
                        )
 
 
                    # ------------------------------------------
                    # Save Conversation
                    # ------------------------------------------
 
                    st.session_state.chat_history.append(
                        {
                            "question": question,
                            "answer": final_answer,
                            "route": route_label
                        }
                    )
 
 
                except Exception as e:
 
                    st.error(
                        f"❌ LangGraph execution failed: {e}"
                    )


    # ==================================================
    # COST TRACKING (cumulative: AI Summary + LangGraph)
    # ==================================================

    st.divider()

    st.subheader("💰 Cost Tracking")

    input_tokens = st.session_state.token_usage["input"]
    output_tokens = st.session_state.token_usage["output"]
    total_tokens = input_tokens + output_tokens
    estimated_cost = total_tokens * 0.000002

    a, b, c = st.columns(3)

    with a:

        st.metric(
            "Input Tokens",
            input_tokens
        )

    with b:

        st.metric(
            "Output Tokens",
            output_tokens
        )

    with c:

        st.metric(
            "Total Tokens",
            total_tokens
        )

    st.metric(
        "Estimated Cost (USD)",
        f"${estimated_cost:.6f}"
    )
 
 
# ==========================================================
# CONVERSATION MEMORY
# ==========================================================
 
if st.session_state.chat_history:
 
    st.divider()
 
    st.subheader(
        "🧠 Conversation Memory"
    )
 
    for index, chat in enumerate(
        st.session_state.chat_history,
        start=1
    ):
 
        st.write(
            f"**Question {index}:** "
            f"{chat['question']}"
        )
 
        if chat.get("route"):
            st.caption(f"Routed to: {chat['route']}")
 
        st.write(
            f"**Answer:** "
            f"{chat['answer']}"
        )
 
 
 
 
          
 