"""Offline agent trajectory and answer-quality evaluations."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, ToolMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from app.agent import build_agent

DATASET_PATH = Path(__file__).parents[1] / "evals" / "golden_dataset.json"


def _load_cases() -> list[dict[str, Any]]:
    with DATASET_PATH.open(encoding="utf-8") as dataset_file:
        return json.load(dataset_file)


class ScriptedChatModel(BaseChatModel):
    case: dict[str, Any]

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools: Any, **kwargs: Any) -> ScriptedChatModel:
        del tools, kwargs
        return self

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        del stop, run_manager, kwargs
        last_message = messages[-1]
        if isinstance(last_message, ToolMessage):
            response = AIMessage(content=str(last_message.content))
        else:
            response = AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": self.case["expected_tool"],
                        "args": self.case["tool_args"],
                        "id": f"call-{self.case['id']}",
                        "type": "tool_call",
                    }
                ],
            )
        return ChatResult(generations=[ChatGeneration(message=response)])


def _scripted_model(case: dict[str, Any]) -> ScriptedChatModel:
    return ScriptedChatModel(case=case)


def test_golden_dataset_has_unique_cases_and_required_fields() -> None:
    cases = _load_cases()

    assert cases
    assert len({case["id"] for case in cases}) == len(cases)
    for case in cases:
        assert case["prompt"]
        assert case["expected_tool"]
        assert case["tool_args"]
        assert case["expected_answer_contains"]


def test_agent_trajectory_uses_expected_tool_and_answers(monkeypatch) -> None:
    monkeypatch.setenv("COMPANY_NAME", "Example Company")
    monkeypatch.setenv("SUPPORT_EMAIL", "help@example.test")

    for case in _load_cases():
        result = build_agent(model=_scripted_model(case)).invoke(
            {"messages": [("user", case["prompt"])]}
        )
        messages = result["messages"]
        tool_calls = [
            tool_call
            for message in messages
            if isinstance(message, AIMessage)
            for tool_call in message.tool_calls
        ]

        assert len(tool_calls) == 1, case["id"]
        assert tool_calls[0]["name"] == case["expected_tool"], case["id"]
        assert tool_calls[0]["args"] == case["tool_args"], case["id"]
        assert case["expected_answer_contains"] in messages[-1].content, case["id"]
