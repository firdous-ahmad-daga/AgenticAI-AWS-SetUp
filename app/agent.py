"""LangGraph orchestration for the company chatbot."""

from __future__ import annotations

import os
from typing import Any

from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI
from langgraph.graph.graph import CompiledGraph
from langgraph.prebuilt import create_react_agent

from app.tools import TOOLS

SYSTEM_PROMPT = """\
You are a helpful company customer-support chatbot.
Answer using the company tools and be clear when information is not configured.
Never invent company policies, product details, prices, or contact information.
If the approved FAQ does not answer a question, say so and direct the user to contact support.
Keep replies concise and professional.
"""


def build_agent(
    model: Runnable[Any, Any] | None = None,
) -> CompiledGraph:
    """Build the LangGraph ReAct agent, allowing a model to be injected for tests."""
    if model is None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "OPENAI_API_KEY is required to run the chatbot. "
                "Set it in the environment or a local .env file."
            )
        model = ChatOpenAI(
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            temperature=0,
            api_key=api_key,
        )

    return create_react_agent(
        model,
        TOOLS,
        state_modifier=SYSTEM_PROMPT,
    )


def ask_company_chatbot(question: str) -> str:
    """Answer one user question using the configured company chatbot."""
    if not question.strip():
        raise ValueError("question must not be empty")

    result = build_agent().invoke({"messages": [("user", question)]})
    return str(result["messages"][-1].content)
