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