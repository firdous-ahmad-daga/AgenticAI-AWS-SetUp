"""HTTP API tests for health and chat routes."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_reports_api_is_live() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_endpoint_returns_chatbot_answer(monkeypatch) -> None:
    def fake_ask_company_chatbot(question: str) -> str:
        assert question == "What are your support hours?"
        return "Support is available on weekdays."

    monkeypatch.setattr("app.main.ask_company_chatbot", fake_ask_company_chatbot)
    response = client.post("/chat", json={"question": "What are your support hours?"})

    assert response.status_code == 200
    assert response.json() == {"answer": "Support is available on weekdays."}


def test_chat_endpoint_rejects_blank_question() -> None:
    response = client.post("/chat", json={"question": "  "})

    assert response.status_code == 422
