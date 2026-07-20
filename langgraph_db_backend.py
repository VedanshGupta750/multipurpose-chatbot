from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage , BaseMessage
from typing import TypedDict , Literal , Annotated
from pydantic import BaseModel , Field 
from langgraph.graph import StateGraph , START , END
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

load_dotenv()
from langgraph.graph.message import add_messages
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage] , add_messages]
    
llm = ChatOpenAI(
    model='gpt-5.4-nano-2026-03-17',
    streaming= True
)
thread_id = 2
CONFIG = {'configurable':{'thread_id': thread_id}} 

def chat_node(state: ChatState) -> ChatState:
    messages = state['messages']
    response = llm.invoke(messages)
    return {'messages': [response]}

connection = sqlite3.connect(database='chatbot.db' , check_same_thread=False)
checkpointer = SqliteSaver(conn=connection)
graph = StateGraph(ChatState)

graph.add_node('chat_node' , chat_node)

graph.add_edge(START , 'chat_node')
graph.add_edge('chat_node' , END)

workflow = graph.compile(checkpointer = checkpointer)

def retrive_all_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    
    return list(all_threads)
    