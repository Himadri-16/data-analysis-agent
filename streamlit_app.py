import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000/analyze"

st.set_page_config(page_title="Data Analysis Agent", page_icon="📊", layout="centered")

st.title("📊 Autonomous Data Analysis Agent")
st.caption(
    "Upload a dataset, ask a question in plain English, and watch the agent "
    "plan, write code, execute it, and self-correct until it has a real answer."
)

with st.sidebar:
    st.header("Settings")
    max_iterations = st.slider(
        "Max iterations",
        min_value=1,
        max_value=10,
        help="Safety cap on how many plan-execute-observe loops the agent can run.",   
    )
    st.markdown("---")
    st.caption("Backend must be running separately:\n\n`uvicorn app.main:app --reload`")

uploaded_file = st.file_uploader("Upload a dataset", type=["csv", "xlsx", "xls"])

question = st.text_input(
    "Ask a question about your data",
    placeholder="e.g. Which year had the most customer sign-ups?",
)

run_button = st.button("Analyze", type="primary", disabled=not (uploaded_file and question))

if run_button:
    with st.spinner("Agent is planning, running code, and reasoning over the results..."):
        try:
            files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
            data = {"question": question, "max_iterations": max_iterations}
            response = requests.post(API_URL, files=files, data=data, timeout=180)
        except requests.exceptions.ConnectionError:
            st.error(
                "Could not reach the backend. Make sure it's running: "
                "`uvicorn app.main:app --reload`"
            )
            st.stop()

    if response.status_code != 200:
        st.error(f"Request failed ({response.status_code}): {response.text}")
        st.stop()
 
    result = response.json()
 
    st.success("Analysis complete")
 
    st.subheader("Final Report")
    st.write(result["final_report"])
 
    st.caption(f"Resolved in {result['iterations_used']} iteration(s)")
 
    st.subheader("Agent Trace")
    st.caption("Every step the agent tried, in order — including any failed attempts it corrected from.")
 
    for i, step in enumerate(result["code_history"], start=1):
        status_icon = "✅" if step["success"] else "❌"
        with st.expander(f"{status_icon} Attempt {i}", expanded=not step["success"]):
            st.code(step["code"], language="python")
            st.text(step["result"])