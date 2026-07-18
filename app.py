import streamlit as st

from src.rag import LoanAdvisor
from src.llm import LLMError


# -------------------------
# Page Configuration
# -------------------------
st.set_page_config(
    page_title="Loan Advisory Chatbot",
    page_icon="🏦",
    layout="wide",
)

st.title("🏦 Loan Advisory Chatbot")
st.caption("Ask questions about home loans, personal loans, eligibility, tenure, EMI, etc.")


# -------------------------
# Load Advisor (only once)
# -------------------------
@st.cache_resource
def load_advisor():
    return LoanAdvisor()


advisor = load_advisor()


# -------------------------
# Chat History
# -------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []


# Display previous messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])


# -------------------------
# Chat Input
# -------------------------
question = st.chat_input("Ask a loan-related question...")

if question:

    # Display user message
    st.session_state.messages.append(
        {"role": "user", "content": question}
    )

    with st.chat_message("user"):
        st.markdown(question)

    # Generate response
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:
                response = advisor.ask(question)

                st.markdown(response.answer)

                # Sources
                if response.sources:
                    with st.expander("📚 Sources"):
                        for src in response.sources:
                            st.write(
                                f"**{src.name}**  (Relevance: {src.score})"
                            )

                # Faithfulness
                if response.faithful is not None:
                    if response.faithful:
                        st.success("Faithfulness Check: PASSED")
                    else:
                        st.warning("Faithfulness Check: WARNING")

                        if response.faithfulness_reason:
                            st.write(
                                response.faithfulness_reason
                            )

                assistant_reply = response.answer

            except LLMError as e:
                assistant_reply = f"❌ {e}"
                st.error(assistant_reply)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": assistant_reply,
        }
    )