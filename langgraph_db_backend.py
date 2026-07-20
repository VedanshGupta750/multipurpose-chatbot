from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage , BaseMessage
from typing import TypedDict , Literal , Annotated
from pydantic import BaseModel , Field 
from langgraph.graph import StateGraph , START , END
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun
from langgraph.graph.message import add_messages

load_dotenv()

## LLm
llm = ChatOpenAI(
    model='gpt-5.4-nano-2026-03-17',
    streaming= True
)

## tools
search_tool = DuckDuckGoSearchRun()

@tool
def calculator(num1:float, num2:float, operation: str)-> dict   :
    """
    Performs basic arithmetic operations.

    Parameters:
        num1 (float): First number
        num2 (float): Second number
        operation (str): '+', '-', '*', '/', '%', or '**'

    Returns:
        float or str: Result of the calculation or an error message.
    """

    if operation == "+":
        return num1 + num2
    elif operation == "-":
        return num1 - num2
    elif operation == "*":
        return num1 * num2
    elif operation == "/":
        if num2 == 0:
            return "Error: Division by zero."
        return num1 / num2
    elif operation == "%":
        if num2 == 0:
            return "Error: Modulo by zero."
        return num1 % num2
    elif operation == "**":
        return num1 ** num2
    else:
        return "Error: Invalid operation."

tools = [calculator , search_tool]
llm_with_tools = llm.bind_tools(tools)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage] , add_messages]
    
thread_id = 2
CONFIG = {'configurable':{'thread_id': thread_id}} 

def chat_node(state: ChatState) -> ChatState:
    messages = state['messages']
    response = llm_with_tools.invoke(messages)
    return {'messages': [response]}

tool_node = ToolNode(tools)
connection = sqlite3.connect(database='chatbot.db' , check_same_thread=False)
checkpointer = SqliteSaver(conn=connection)

graph = StateGraph(ChatState)

graph.add_node('chat_node' , chat_node)
graph.add_node('tools' , tool_node)

graph.add_edge(START , 'chat_node')
graph.add_conditional_edges('chat_node', tools_condition)
graph.add_edge('tools' , 'chat_node')
graph.add_edge('chat_node' , END)

workflow = graph.compile(checkpointer = checkpointer)
from IPython.display import Image
Image(workflow.get_graph().draw_mermaid_png())

def retrive_all_threads():
    all_threads = set()
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    
    return list(all_threads)
    