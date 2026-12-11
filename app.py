"""Streamlit interface for the CAP 931 AI Sales Research Assistant."""
import streamlit as st

from michael_kearns_capstone.models import SalesInputs, extract_uploaded_text
from michael_kearns_capstone.workflow import run_sales_workflow

st.set_page_config(
    page_title="CAP 931 Sales Research Assistant",
    page_icon="🤖",
    layout="wide",
)
st.title("AI Sales Research Assistant")
st.caption("CAP 931 • Multi-Agent Sales Research • Groq + LangChain + Streamlit")

with st.sidebar:
    st.header("Execution mode")
    mode = st.radio(
        "Choose a mode",
        ["demo", "live"],
        format_func=lambda m: {
            "demo": "Offline demo (no API key)",
            "live": "Live Groq (public web retrieval + API charges may apply)",
        }[m],
    )
    alert_keywords = st.text_input(
        "Optional alert keywords (comma-separated)",
        placeholder="e.g., AI, expansion, 10-K, security",
    )
    uploaded_file = st.file_uploader(
        "Optional product sheet/deck (.txt, .md, .pdf, .docx)",
        type=["txt", "md", "pdf", "docx"],
    )

with st.form("sales_form"):
    st.subheader("Account information")
    left, right = st.columns(2)
    with left:
        product_name = st.text_input(
            "Product name", "Intelligent Analytics Platform"
        )
        company_url = st.text_input(
            "Prospective company URL", "https://www.snowflake.com"
        )
        product_category = st.text_input(
            "Product category", "Cloud Data Platform"
        )
    with right:
        target_customer = st.text_input(
            "Target customer", "VP of Data & Analytics"
        )
        competitors = st.text_area(
            "Competitor URLs (one per line)",
            "https://www.databricks.com",
        )
        value_proposition = st.text_area(
            "Value proposition",
            "Accelerate analytics delivery and unify governed data workflows.",
        )
    submitted = st.form_submit_button("Generate sales report", type="primary")

if submitted:
    st.session_state.pop("result", None)
    st.session_state.pop("alert_keywords_used", None)
    try:
        doc_text = ""
        if uploaded_file is not None:
            doc_text = extract_uploaded_text(
                uploaded_file.name, uploaded_file.getvalue()
            )
        inputs = SalesInputs.from_form(
            product_name,
            company_url,
            product_category,
            competitors,
            value_proposition,
            target_customer,
            product_doc_text=doc_text,
            alert_keywords=alert_keywords,
        )
        with st.spinner("Running sales research workflow..."):
            st.session_state["result"] = run_sales_workflow(inputs, mode=mode)
            st.session_state["company_id"] = inputs.company_id
            st.session_state["alert_keywords_used"] = inputs.alert_keywords
    except Exception as exc:
        st.error(str(exc))

result = st.session_state.get("result")
if result is not None:
    cid = st.session_state.get("company_id", "account")
    used_keywords = st.session_state.get("alert_keywords_used", ())
    if used_keywords:
        st.info(
            "Alert keywords evaluated on-demand for this run: "
            + ", ".join(f"`{kw}`" for kw in used_keywords)
            + " (see **Alert Keyword Matches** in the report below)."
        )
    st.markdown(result.report)
    st.download_button(
        label="Download one-page brief (.md)",
        data=result.report,
        file_name=f"{cid}_sales_brief.md",
        mime="text/markdown",
    )
    with st.expander("Research notes & metadata"):
        st.caption(
            f"Mode: {result.mode} | Model: {result.model} | Tool called: {result.tool_called}"
        )
        st.markdown(result.research)
