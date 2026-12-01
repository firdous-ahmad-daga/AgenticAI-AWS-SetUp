"""Unit and contract tests for deterministic chatbot tools."""

from app.tools import get_company_info, search_company_faq


def test_company_info_uses_configured_contact(monkeypatch) -> None:
    monkeypatch.setenv("COMPANY_NAME", "Contoso")
    monkeypatch.setenv("SUPPORT_EMAIL", "help@contoso.test")

    result = get_company_info.invoke({"topic": "contact"})

    assert "Contoso" in result
    assert "help@contoso.test" in result


def test_faq_returns_matching_support_hours() -> None:
    result = search_company_faq.invoke({"query": "customer support hours"})

    assert "Monday through Friday" in result


def test_faq_does_not_invent_unknown_answer() -> None:
    result = search_company_faq.invoke({"query": "where is the nearest office"})

    assert "couldn't find a matching answer" in result


def test_faq_handles_empty_query() -> None:
    result = search_company_faq.invoke({"query": "   "})

    assert result == "Please provide a question or topic to search the FAQ."
