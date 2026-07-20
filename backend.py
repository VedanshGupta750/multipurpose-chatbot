from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage , BaseMessage
from typing import TypedDict , Literal , Annotated
from pydantic import BaseModel , Field 
from langgraph.graph import StateGraph , START , END
from langgraph.checkpoint.memory import MemorySaver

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

checkpointer = MemorySaver()
graph = StateGraph(ChatState)

graph.add_node('chat_node' , chat_node)

graph.add_edge(START , 'chat_node')
graph.add_edge('chat_node' , END)

workflow = graph.compile(checkpointer = checkpointer)

# for message_chunk , metadata in workflow.stream(
#     {'messages':[HumanMessage('Give me an essay about USA in 500 words.')]},
#     config= {'configurable':{'thread_id': thread_id}},
#     stream_mode= 'messages'
# ):
#     if message_chunk.content:
#         print(message_chunk.content , end=" ", flush=True)