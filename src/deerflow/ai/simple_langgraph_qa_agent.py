"""
Simple LangGraph QA agent with one chatbot node.
The chatbot node uses HttpQwenLLM to generate answers.
"""

from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages

from http_qwen_llm import HttpQwenLLM


class QAState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


llm = HttpQwenLLM(api_url="http://127.0.0.1:8000/infer")


def chatbot(state: QAState) -> QAState:
    user_msg = state["messages"][-1]
    answer = llm.invoke(user_msg.content)
    return {"messages": [AIMessage(content=answer)]}


graph_builder = StateGraph(QAState)
graph_builder.add_node("chatbot", chatbot)
graph_builder.add_edge(START, "chatbot")
graph_builder.add_edge("chatbot", END)
qa_agent = graph_builder.compile()


def ask(question: str) -> str:
    result = qa_agent.invoke({"messages": [HumanMessage(content=question)]})
    return result["messages"][-1].content


if __name__ == "__main__":
    query = "请简要介绍一下你自己。"
    print("Q:", query)
    print("A:", ask(query))
