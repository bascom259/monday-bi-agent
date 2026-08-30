import os
import streamlit as st
import pandas as pd
import plotly.express as px
from dotenv import load_dotenv
from google import genai

from monday_api import fetch_board_items
from data_cleaner import clean_deals_data, clean_work_orders_data

st.set_page_config(page_title="Monday BI Agent & Executive Dashboard", layout="wide")

load_dotenv()
API_KEY = os.getenv("MONDAY_API_KEY")
DEALS_BOARD_ID = os.getenv("DEALS_BOARD_ID")
WORK_ORDERS_BOARD_ID = os.getenv("WORK_ORDERS_BOARD_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

st.title("🤖 Monday.com Business Intelligence Agent & Dashboard")

if not API_KEY or not DEALS_BOARD_ID or not WORK_ORDERS_BOARD_ID:
    st.error("Missing API Key or Board IDs in .env file! Please check your credentials.")
    st.stop()

@st.cache_data(ttl=300)
def load_data():
    raw_deals = fetch_board_items(DEALS_BOARD_ID, API_KEY)
    raw_work_orders = fetch_board_items(WORK_ORDERS_BOARD_ID, API_KEY)
    
    deals_df = clean_deals_data(raw_deals)
    wo_df = clean_work_orders_data(raw_work_orders)
    return deals_df, wo_df

with st.spinner("Fetching live board data dynamically from monday.com..."):
    try:
        deals_df, wo_df = load_data()
    except Exception as e:
        st.error(f"Error fetching data: {e}")
        st.stop()

# Helper function for metric currency formatting
def format_currency(val):
    if val >= 1e9:
        return f"₹{val/1e9:.2f}B"
    elif val >= 1e7:
        return f"₹{val/1e7:.2f} Cr"
    elif val >= 1e5:
        return f"₹{val/1e5:.2f} L"
    return f"₹{val:,.2f}"

# Sidebar Filters
st.sidebar.header("Filter Options")
status_list = [s for s in deals_df["Deal Status"].dropna().unique().tolist() if s != "Unknown"] if "Deal Status" in deals_df.columns else []
selected_statuses = st.sidebar.multiselect("Select Deal Status", options=status_list, default=status_list)

filtered_deals = deals_df[deals_df["Deal Status"].isin(selected_statuses)] if selected_statuses else deals_df

# Top KPI Metric Cards
col1, col2, col3, col4 = st.columns(4)
total_deal_val = filtered_deals["Masked Deal value"].sum() if "Masked Deal value" in filtered_deals.columns else 0
total_deals_count = len(filtered_deals)
open_deals_count = len(filtered_deals[filtered_deals["Deal Status"] == "Open"]) if "Deal Status" in filtered_deals.columns else 0
total_wo_count = len(wo_df)

col1.metric("Total Deal Value", format_currency(total_deal_val))
col2.metric("Total Deals", total_deals_count)
col3.metric("Open Deals", open_deals_count)
col4.metric("Total Work Orders", total_wo_count)

st.markdown("---")

# Main Navigation Tabs
tab_ai, tab_deals, tab_wo, tab_leadership = st.tabs([
    "💬 AI BI Agent", 
    "📉 Deal Funnel", 
    "📋 Work Orders", 
    "📝 Leadership Update"
])

# ----------------- TAB 1: SINGLE-RESPONSE STREAMING LLM BI AGENT -----------------
with tab_ai:
    st.subheader("Ask Founder-Level BI Questions")
    st.caption("Powered by Gemini 2.5 Flash streaming. Ask open-ended questions about revenue, pipeline health, sectors, or execution.")

    # Single query input interface
    user_query = st.text_input("Enter your business query:", placeholder="e.g., How's our pipeline looking for the energy sector?")
    
    if st.button("Ask Agent") and user_query:
        if not GEMINI_API_KEY:
            st.error("Missing `GEMINI_API_KEY` in environment variables! Please add it to your .env file.")
        else:
            try:
                # Optimized compact context for fast token processing
                deals_by_status = deals_df['Deal Status'].value_counts().to_dict() if 'Deal Status' in deals_df else {}
                deals_by_stage = deals_df['Deal Stage'].value_counts().to_dict() if 'Deal Stage' in deals_df else {}
                wo_status_dist = wo_df['Execution Status'].value_counts().to_dict() if 'Execution Status' in wo_df else {}
                
                deals_sample = deals_df.head(25).to_json(orient="records", date_format="iso")
                wo_sample = wo_df.head(25).to_json(orient="records", date_format="iso")
                
                prompt = f"""
You are an executive Business Intelligence AI Agent for startup founders and leadership.
Answer the query using live monday.com board data metrics provided below.

EXECUTIVE METRIC SUMMARY:
- Total Pipeline Value: {format_currency(total_deal_val)}
- Total Deals Count: {total_deals_count} (Open: {open_deals_count})
- Deals Breakdown by Status: {deals_by_status}
- Deals Breakdown by Stage: {deals_by_stage}
- Total Work Orders Count: {total_wo_count}
- Work Orders Execution Breakdown: {wo_status_dist}

DATA SAMPLE (JSON):
Deals Sample: {deals_sample}
Work Orders Sample: {wo_sample}

GUIDELINES:
1. Executive Tone: Answer directly using Markdown bolding and bullet points.
2. Financial Precision: Calculate numbers clearly.
3. Caveats: Note any data hygiene issues or unassigned fields explicitly if relevant.

USER QUERY: {user_query}
"""

                client = genai.Client(api_key=GEMINI_API_KEY)
                
                st.markdown("### Agent Insights")
                
                def stream_generator():
                    response_stream = client.models.generate_content_stream(
                        model='gemini-2.5-flash',
                        contents=prompt
                    )
                    for chunk in response_stream:
                        if chunk.text:
                            yield chunk.text

                # Renders only the stream for the current active query
                st.write_stream(stream_generator)
                
            except Exception as e:
                st.error(f"Error querying Gemini API: {e}")

# ----------------- TAB 2: DEALS FUNNEL -----------------
with tab_deals:
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Deal Value by Stage")
        if "Deal Stage" in filtered_deals.columns:
            stg_df = filtered_deals.groupby("Deal Stage")["Masked Deal value"].sum().reset_index()
            fig = px.bar(stg_df, x="Deal Stage", y="Masked Deal value", color="Deal Stage", text_auto=".2s")
            fig.update_layout(showlegend=False, xaxis_tickangle=-45)
            st.plotly_chart(fig, width="stretch")
    with c2:
        st.subheader("Deals Distribution")
        if "Deal Status" in filtered_deals.columns:
            st_df = filtered_deals["Deal Status"].value_counts().reset_index()
            st_df.columns = ["Status", "Count"]
            st.plotly_chart(px.pie(st_df, names="Status", values="Count", hole=0.4), width="stretch")
            
    st.dataframe(filtered_deals, width="stretch")

# ----------------- TAB 3: WORK ORDERS -----------------
with tab_wo:
    c3, c4 = st.columns(2)
    with c3:
        st.subheader("Work Orders Execution")
        if "Execution Status" in wo_df.columns:
            ex_df = wo_df["Execution Status"].value_counts().reset_index()
            ex_df.columns = ["Status", "Count"]
            st.plotly_chart(px.bar(ex_df, x="Status", y="Count", color="Status"), width="stretch")
    with c4:
        st.subheader("Nature of Work")
        if "Nature of Work" in wo_df.columns:
            nat_df = wo_df["Nature of Work"].value_counts().reset_index()
            nat_df.columns = ["Nature", "Count"]
            st.plotly_chart(px.pie(nat_df, names="Nature", values="Count"), width="stretch")
            
    st.dataframe(wo_df, width="stretch")

# ----------------- TAB 4: LEADERSHIP BRIEFING -----------------
with tab_leadership:
    st.subheader("📌 Executive Leadership Briefing")
    st.write("Generate an automated summary memo for executive check-ins using Gemini 2.5 Flash.")
    
    if st.button("Generate Leadership Report"):
        if not GEMINI_API_KEY:
            st.error("Missing `GEMINI_API_KEY` in environment variables!")
        else:
            try:
                memo_prompt = f"""
You are an executive Chief of Staff. Generate a concise, polished Executive Leadership Briefing memo summarizing current business performance.

METRIC SUMMARY:
- Active Pipeline Value: {format_currency(filtered_deals['Masked Deal value'].sum())}
- Total Deals Count: {len(deals_df)} ({len(deals_df[deals_df['Deal Status'] == 'Open']) if 'Deal Status' in deals_df else 0} Open)
- Work Orders Tracked: {len(wo_df)}
- Work Order Statuses: {wo_df['Execution Status'].value_counts().to_dict() if 'Execution Status' in wo_df else {}}

STRUCTURE YOUR RESPONSE AS FOLLOWS:
1. Executive Summary & Pipeline Highlights
2. Operations & Work Order Fulfillment Metrics
3. Key Sector & Revenue Insights
4. Data Resilience & Quality Caveats (e.g., missing close dates or unassigned values)
"""

                client = genai.Client(api_key=GEMINI_API_KEY)
                
                def stream_memo():
                    response_stream = client.models.generate_content_stream(
                        model='gemini-2.5-flash',
                        contents=memo_prompt
                    )
                    for chunk in response_stream:
                        if chunk.text:
                            yield chunk.text

                st.write_stream(stream_memo)
            except Exception as e:
                st.error(f"Error generating memo: {e}")