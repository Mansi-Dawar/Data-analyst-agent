import matplotlib.pyplot as plt
import streamlit as st
 
def revenue_chart(df):
    if "Month" in df.columns and "Revenue" in df.columns:
        revenue = df.groupby("Month")["Revenue"].sum()
 
        fig, ax = plt.subplots()
        ax.bar(revenue.index, revenue.values)
 
        ax.set_title("Revenue by Month")
        ax.set_xlabel("Month")
        ax.set_ylabel("Revenue")
 
        st.pyplot(fig)
 
def sales_chart(df):
    if "Month" in df.columns and "Sales" in df.columns:
        sales = df.groupby("Month")["Sales"].sum()
 
        fig, ax = plt.subplots()
        ax.plot(sales.index, sales.values, marker="o")
 
        ax.set_title("Sales Trend")
        ax.set_xlabel("Month")
        ax.set_ylabel("Sales")
 
        st.pyplot(fig)
 