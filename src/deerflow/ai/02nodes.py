
import datetime
import operator
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage

from langgraph.graph import START, END, StateGraph
from langgraph.graph.message import add_messages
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



graph_builder = StateGraph(SimpleState)
graph_builder.add_node("simple node", simple_node)
graph_builder.add_node("llm node", llm_node, )

graph_builder.add_edge(START, "simple node")
graph_builder.add_edge("simple node", "llm node")
graph_builder.add_edge("llm node", END)

graph = graph_builder.compile()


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
        last = state["messages"][-1]
        if isinstance(last, AIMessage):
            print("Assistant:", last.content)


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
