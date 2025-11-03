import streamlit as st
from main import ask_question

st.set_page_config(page_title="LawBot - Corporate & Commercial Law", page_icon="⚖️")

st.title("⚖️ LawBot")
st.markdown("Ask me anything about corporate or commercial law in India!")

# Simple chat history setup
if "history" not in st.session_state:
    st.session_state["history"] = []

user_input = st.text_input("Your question:", "")

if st.button("Ask"):
    if user_input:
        answer = ask_question(user_input)
        st.session_state["history"].append((user_input, answer))

# Display chat history
for question, answer in reversed(st.session_state["history"]):
    st.markdown(f"**🧑 You:** {question}")
    st.markdown(f"**🤖 LawBot:** {answer}")
    st.markdown("---")
