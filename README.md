# 🤖 Monday.com Business Intelligence Agent & Executive Dashboard

An executive-level Business Intelligence (BI) web application built with **Streamlit**, **Pandas**, **Plotly**, and **Google Gemini 2.5 Flash** using the official `google-genai` SDK.

This application dynamically fetches data from monday.com boards (Deals Pipeline and Work Orders), cleans and normalizes the data, presents visual metrics and funnel distributions, and features an interactive LLM BI Agent capable of answering complex, open-ended business queries.

---

## 🌟 Key Features

1. **💬 Real-Time Streaming AI BI Agent (`gemini-2.5-flash`)**:
   - Supports natural language querying regarding revenue, sector performance, execution bottlenecks, and cross-board insights.
   - Streams responses token-by-token using `client.models.generate_content_stream()`.
   - Single-response UI focused on displaying immediate, context-aware answers without clutter.

2. **📊 Executive Dashboard & Interactive Charts**:
   - **Deal Funnel Analysis**: Monetary value grouped by stage and status distribution (Pie & Bar charts via Plotly).
   - **Work Order Execution Tracking**: Breakdown of project fulfillment statuses and nature of work.
   - Dynamic sidebar status filtering and top KPI metric cards (Total Deal Value, Deal Counts, Work Orders).

3. **📝 Automated Leadership Update Memo**:
   - Generates executive briefing reports structured for chief-of-staff updates.

4. **⚡ Data Normalization & Hygiene Handling**:
   - Automatic currency parsing, date handling, missing value masking, and detection of stage-status mismatches.

---

## 🛠️ Tech Stack & Architecture

- **Frontend / UI**: Streamlit
- **Data Manipulation & Visualization**: Pandas, Plotly Express
- **LLM Integration**: `google-genai` (Gemini 2.5 Flash Model)
- **API Communication**: monday.com GraphQL API, Python `dotenv`

---

## ⚙️ Project Structure

```text
monday-bi-agent/
├── app.py                 # Main Streamlit application entry point
├── monday_api.py         # Dynamic GraphQL API fetcher for monday.com boards
├── data_cleaner.py       # Data cleaning, type conversion, and transformation logic
├── requirements.txt      # Project dependencies
├── .env                  # Environment variables (API Keys & Board IDs)
├── Decision_Log.md       # Architectural decision log & trade-off analysis
└── README.md             # Setup and deployment documentation