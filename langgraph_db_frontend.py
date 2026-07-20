import streamlit as st
from langgraph_db_backend import workflow , retrive_all_threads
from langchain_core.messages import HumanMessage
import uuid
from langsmith import traceable


## Utility function

def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id


def reset_conversation():
    thread_id =generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_threads(st.session_state['thread_id'])
    st.session_state['message'] =[]


def add_threads(thread_id):
    if thread_id not in st.session_state['chat_thread']:
        st.session_state['chat_thread'].append(thread_id)


def load_conversation(thread_id):
    return workflow.get_state({"configurable": {"thread_id":thread_id}}).values['messages']
    

## session setup
if 'message' not in st.session_state:
    st.session_state['message'] =[]

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_thread' not in st.session_state:
    st.session_state['chat_thread'] = retrive_all_threads()

add_threads(st.session_state['thread_id'])

## sidebar
st.sidebar.title("Lang Chat")
if st.sidebar.button("New Chat"):
    reset_conversation()

st.sidebar.header("My Conversations")

for thread_id in st.session_state['chat_thread'][::-1]:
    if st.sidebar.button(str(thread_id)):
        st.session_state['thread_id'] = thread_id
        messages = load_conversation(thread_id)
        
        temp_message=[]
        for message in messages:
            if isinstance(message, HumanMessage):
                role = "user"
            else:
                role = "assistant"

            temp_message.append(
                {
                    "role": role,
                    "content": message.content,
                }
            )
        st.session_state['message'] = temp_message

CONFIG ={
    "configurable": {"thread_id": st.session_state["thread_id"]},
    "metadata": {
    "thread_id": st.session_state["thread_id"],
    },
    "run_name": "chat_turn"
    }
## main ui
for message in st.session_state['message']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input = st.chat_input('Type Here:')


if user_input:
    st.session_state['message'].append({'role':'user' , 'content':user_input})
    with st.chat_message('user'):
        st.text(user_input)
    
    with st.chat_message("assistant"):
        ai_message = st.write_stream(
            message_chunk.content
            for message_chunk, metadata in workflow.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config= CONFIG,
                stream_mode="messages",
            )
            if message_chunk.content
        )

    st.session_state["message"].append(
        {"role": "assistant", "content": ai_message}
    )
        