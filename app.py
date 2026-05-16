import streamlit as st
from langchain_core.messages import HumanMessage
from matching_agent import matching_agent

st.title("🤝 AI Recruitment Matching Agent")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "recruitment_session_1"
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Enter Job Description or chat with the agent..."):
    # Append user message to UI
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Run LangGraph Agent
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    input_message = HumanMessage(content=prompt)

    with st.spinner("Agent is thinking..."):
        # Stream the agent's graph execution
        for event in matching_agent.stream({"messages": [input_message]}, config):
            for node, state_update in event.items():
                if "messages" in state_update:
                    bot_response = state_update["messages"][-1].content
                    st.session_state.messages.append({"role": "assistant", "content": bot_response})
                    with st.chat_message("assistant"):
                        st.markdown(bot_response)