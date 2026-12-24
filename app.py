"""Streamlit web page for the research agent."""

import streamlit as st

from research_agent import run_research

st.set_page_config(page_title="AI Research Agent", page_icon="🔎")
st.title("AI Research Agent")
st.write("Enter a topic. The agent searches the web and writes a report.")

# The key is stored in Streamlit Cloud "Secrets", never in the code
try:
    api_key = st.secrets["GROQ_API_KEY"]
except Exception:
    st.error("GROQ_API_KEY is missing. Add it in your app's Settings > Secrets.")
    st.stop()

with st.form("research_form"):
    topic = st.text_input(
        "Research topic", placeholder="Example: Solar energy in Pakistan"
    )
    submitted = st.form_submit_button("Write report")

if submitted:
    if not topic.strip():
        st.warning("Please type a topic first.")
    else:
        try:
            with st.spinner("Researching. This can take 1 to 3 minutes..."):
                report, sources = run_research(topic.strip(), api_key)
            # session_state keeps the report on screen after a download click
            st.session_state.report = report
            st.session_state.sources = sources
        except Exception as error:
            st.session_state.pop("report", None)
            if "rate" in str(error).lower() and "limit" in str(error).lower():
                st.error("Groq's free limit was reached. Wait a minute and retry.")
            else:
                st.error(f"Something went wrong: {error}")

if "report" in st.session_state:
    links = "\n".join(
        f"- [{title}]({url})" for url, title in st.session_state.sources.items()
    )
    full_report = f"{st.session_state.report}\n\n## Sources searched\n{links}"
    st.markdown(full_report)
    st.download_button("Download report", full_report, file_name="report.md")
