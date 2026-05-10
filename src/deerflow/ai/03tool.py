import datetime
import operator
import uuid
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, ToolMessage
from langchain_core.messages.tool import tool_call
from langchain_core.tools import tool

from langgraph.graph import START, END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from typing import Optional, TypedDict, Annotated


# Step 1: define state
class SimpleState(TypedDict):
    # 消息历史，自动追加消息
    messages: Annotated[list[AnyMessage], add_messages] = []

    # 普通字段
    user_id: str = ""
    session_id: str = ""
    thread_id: str = ""
    timestamp: datetime.datetime = datetime.datetime.now()

    # 可选字段
    error: Optional[str] = None

    # 计数器（节点返回值与当前值做加法合并，须传增量，例如 return {"retry_count": 1}）
    retry_count: Annotated[int, operator.add] = 0


# Step 2: define nodes
def simple_node(state: SimpleState):
    # 必须与状态 schema 对应：返回要合并进 state 的字典；
    # 单独 return AIMessage 时，updates 流下会变成 None。
    return {
        "messages": [
            AIMessage(content="西风吹老洞庭波，一夜湘君白发多。"),
        ],
    }


def llm_node(state: SimpleState):
    return {"messages": [AIMessage(content="醉后不知天在水，满船清梦压星河。")]}


def invoke_graph_once(user_input: str) -> SimpleState:
    """单次 `invoke`，跑完整条图链后返回合并后的完整状态。"""
    initial_state: SimpleState = {
        "messages": [HumanMessage(content=user_input)],
    }
    return graph.invoke(initial_state)


def stream_graph_updates(user_input: str):
    initial_state = {"messages": [HumanMessage(content=user_input)]}
    # 默认 stream_mode 为 "updates"，值为 None / 增量；要打完整 state 应用 "values"。
    for state in graph.stream(initial_state, stream_mode="values"):
        print(40 * "==")
        for message in state["messages"]:
            if isinstance(message, HumanMessage):
                print("Human: ", message.content)
            elif isinstance(message, AIMessage):
                if len(message.tool_calls) == 0:
                    print("AI: ", message.content)
                else:
                    print("Tool Call: ", message.tool_calls)
            elif isinstance(message, ToolMessage):
                print("Tool Call Feedback: ", message.content)



# 首先要定义工具，并把工具绑定到llm上，这样llm的回复可能会包含tool call。
# 其次，要实现工具的具体逻辑，工具运行在一个节点上
# 最后，添加路由边，根据message是否包含tool call，决定是否路由到工具节点上

# step 3. 定义工具 + 定义工具节点
@tool
def search(topic: str) -> str:
    """Tool 应返回字符串等可被转成 ToolMessage 的结果；不要在这里塞 AIMessage。"""
    return f"[search] topic={topic!r}"

tools = [search]
tool_node = ToolNode(tools=tools)

# 这里我手动添加一个返回tool call的节点，相当于模拟llm发起工具调用
def tool_call_node(state: SimpleState):
    tid = f"call_{uuid.uuid4().hex[:16]}"
    topic = state["messages"][0].content
    return {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[
                    tool_call(
                        name="search",
                        args={"topic": topic},
                        id=tid,
                    ),
                ],
            ),
        ],
    }


def route_tools_edge(state: SimpleState):
    if isinstance(state, list):
        ai_message = state[-1]
    elif messages := state.get("messages", []):
        ai_message = messages[-1]
    else:
        raise ValueError(f"No messages found in input state to tool_edge: {state}")
    
    if hasattr(ai_message, "tool_calls") and len(ai_message.tool_calls) > 0:
        return "tools"
    return END


graph_builder = StateGraph(SimpleState)
graph_builder.add_node("simple node", simple_node)
graph_builder.add_node("llm node", llm_node)
graph_builder.add_node("tool call node", tool_call_node)
graph_builder.add_node("tools", tool_node)

graph_builder.add_edge(START, "simple node")
graph_builder.add_edge("simple node", "llm node")
graph_builder.add_edge("llm node", "tool call node") # 为了模拟工具调用，这里直连tool call节点
graph_builder.add_conditional_edges("tool call node", route_tools_edge)
graph_builder.add_edge("tools", END)

graph = graph_builder.compile()



if __name__ == "__main__":
    try:
        user_input = input("User: ")
        if user_input.lower() in ["quit", "exit", "q"]:
            print("Goodbye!")
        stream_graph_updates(user_input)
    except Exception:
        # fallback if input() is not available
        user_input = "What do you know about LangGraph?"
        print("User: " + user_input)
        stream_graph_updates(user_input)
