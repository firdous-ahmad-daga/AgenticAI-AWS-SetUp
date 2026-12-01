"""Deterministic company information tools used by the chatbot."""

from __future__ import annotations

import os
import re
from typing import Annotated, TypedDict

from langchain_core.tools import tool
from pydantic import BaseModel, Field


class CompanyInfoInput(BaseModel):
    """Input schema for retrieving company contact details."""

    topic: Annotated[
        str,
        Field(
            description="The company information the user is asking for, such as contact details."
        ),
    ]


class FAQSearchInput(BaseModel):
    """Input schema for searching the approved sample FAQ."""

    query: Annotated[
        str,
        Field(description="A concise question or topic to search for in the company FAQ."),
    ]


class FAQEntry(TypedDict):
    id: str
    question: str
    answer: str
    keywords: tuple[str, ...]


_FAQ_ENTRIES: tuple[FAQEntry, ...] = (
    {
        "id": "support-hours",
        "question": "When is customer support available?",
        "answer": (
            "The sample support team is available Monday through Friday, 9:00 AM to 5:00 PM "
            "local time, excluding public holidays. Replace these sample hours with your "
            "company's verified hours."
        ),
        "keywords": ("support", "hours", "available", "open", "help"),
    },
    {
        "id": "returns",
        "question": "What is the return or cancellation policy?",
        "answer": (
            "This starter project does not define a return or cancellation policy. "
            "Please contact the company team for the current policy."
        ),
        "keywords": ("return", "refund", "cancel", "cancellation", "policy"),
    },
    {
        "id": "products",
        "question": "Where can I learn about products and services?",
        "answer": (
            "Product and service details are not configured in this starter project. "
            "Please contact the company team for verified information."
        ),
        "keywords": ("product", "service", "offering", "plans", "pricing"),
    },
)


def _terms(text: str) -> set[str]:
    stop_words = {"a", "are", "can", "for", "how", "i", "is", "the", "to", "what", "when", "where"}
    return set(re.findall(r"[a-z0-9]+", text.casefold())) - stop_words


@tool(args_schema=CompanyInfoInput)
def get_company_info(topic: str) -> str:
    """Return configured company name and support contact information."""
    del topic
    company_name = os.getenv("COMPANY_NAME", "Example Company")
    support_email = os.getenv("SUPPORT_EMAIL", "help@example.test")
    return (
        f"{company_name} customer support can be reached at {support_email}. "
        "Update COMPANY_NAME and SUPPORT_EMAIL with verified company details."
    )


@tool(args_schema=FAQSearchInput)
def search_company_faq(query: str) -> str:
    """Search the configured sample FAQ and return the closest relevant entry."""
    query_terms = _terms(query)
    if not query_terms:
        return "Please provide a question or topic to search the FAQ."

    scored_entries = [
        (
            len(query_terms & _terms(f"{entry['question']} {' '.join(entry['keywords'])}")),
            entry,
        )
        for entry in _FAQ_ENTRIES
    ]
    score, best_entry = max(scored_entries, key=lambda match: match[0])
    if score == 0:
        return (
            "I couldn't find a matching answer in the configured FAQ. "
            "Please contact the company team for verified information."
        )
    return f"{best_entry['question']} {best_entry['answer']}"


TOOLS = [get_company_info, search_company_faq]
