Here are the full, ready-to-use markdown contents for both `README.md` and `Decision_Log.md`.

You can copy and paste these directly into their respective files in your repository.

---

### `README.md`

```markdown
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

```

---

## 🚀 Local Setup & Installation

### 1. Prerequisites

* Python 3.9+
* A valid monday.com API key & Board IDs
* A valid Gemini API key (`GEMINI_API_KEY`)

### 2. Installation Steps

1. **Clone the repository**:
```bash
git clone [https://github.com/YOUR-USERNAME/monday-bi-agent.git](https://github.com/YOUR-USERNAME/monday-bi-agent.git)
cd monday-bi-agent

```


2. **Create a virtual environment**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

```


3. **Install dependencies**:
```bash
pip install -r requirements.txt

```


4. **Configure Environment Variables**:
Create a `.env` file in the root directory:
```env
MONDAY_API_KEY=your_monday_api_key_here
DEALS_BOARD_ID=your_deals_board_id_here
WORK_ORDERS_BOARD_ID=your_work_orders_board_id_here
GEMINI_API_KEY=your_gemini_api_key_here

```


5. **Run the Streamlit app**:
```bash
streamlit run app.py

```



---

## ☁️ Deployment on Streamlit Community Cloud

1. Push code to your public GitHub repository.
2. Log into [share.streamlit.io](https://share.streamlit.io/) and create a **New App**.
3. Select your repository, branch (`main`), and set **Main file path** to `app.py`.
4. Under **Advanced settings $\rightarrow$ Secrets**, add your `.env` variables in TOML format:
```toml
MONDAY_API_KEY = "your_monday_api_key"
DEALS_BOARD_ID = "your_deals_board_id"
WORK_ORDERS_BOARD_ID = "your_work_orders_board_id"
GEMINI_API_KEY = "your_gemini_api_key"

```


5. Click **Deploy**.

```

---

### `Decision_Log.md`

```markdown
# 📑 Decision Log & Architecture Rationale

## 1. Key Assumptions Made

* **Dynamic Data Ingestion via GraphQL API**: Assumed monday.com board schemas can evolve over time. Used dynamic column key extraction in `monday_api.py` rather than hardcoding static IDs to preserve resilience against board layout changes.
* **Currency Formatting & Masked Deal Values**: Assumed monetary values in the Deals board are numeric or standard currency strings (e.g., INR ₹). Implemented robust clean-up helpers to handle scale formats (Lakhs, Crores, Billions) for executive metric rendering.
* **Data Hygiene & Stage Mismatches**: Assumed operational stages (e.g., "Work Order Received", "Project Won") might lag in board status updates. Configured the system prompt to instruct Gemini to detect and highlight data quality caveats explicitly (e.g., Open deals sitting in Won stages).

---

## 2. Trade-Offs Chosen & Engineering Rationale

* **Compact Metric Payload Context vs. Full Data Dumps**:
  * *Trade-off*: Sending raw, serialized JSON for hundreds of rows caused significant prompt token bloat and increased response latency up to ~60 seconds.
  * *Decision*: Compacted the prompt payload by passing pre-aggregated metric summaries (counts, stage values, distribution dictionaries) alongside representative sample slices (head 25 rows). This reduced latency to seconds while maintaining context quality.
* **Token Streaming (`generate_content_stream`) vs. Synchronous Calls**:
  * *Trade-off*: Synchronous execution holds the Streamlit UI spinner locked until completion.
  * *Decision*: Adopted token streaming using `client.models.generate_content_stream()` and `st.write_stream()`, delivering immediate visual feedback and a responsive UI experience.
* **Single Active Query Display vs. Chat History Stack**:
  * *Trade-off*: Storing extensive past chat sessions in Streamlit `session_state` caused visual component re-rendering overlaps on full script reruns.
  * *Decision*: Opted for a focused, clean single-query display for active BI inquiries while maintaining tab separation for analytical dashboards.

---

## 3. Interpretation of Leadership Updates

* Executive leadership requires high-level summaries that synthesize sales velocity against operational delivery without requiring manual data cross-referencing.
* Developed **Tab 4 (Leadership Briefing)** to automatically process pipeline value, deal stage counts, and execution status breakdowns into a structured memo format (Executive Summary, Fulfillment Metrics, Sector Performance, Data Hygiene Caveats).

---

## 4. Future Improvements & Roadmap

1. **Tool-Calling / Agentic Sub-Querying**:
   - Implement function calling via `google-genai` tools so the model dynamically executes pandas filtering or querying on demand rather than relying on initial payload samples.
2. **Webhook Cache Invalidation**:
   - Upgrade the current 300-second `@st.cache_data` TTL mechanism to respond directly to incoming monday.com webhooks for instant cache clearing upon board mutations.
3. **Automated Export**:
   - Add one-click PDF/CSV exporting for generated executive briefing memos and filtered board tables.

```