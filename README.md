# Company Chatbot

A LangGraph-based company support chatbot with deterministic, Pydantic-validated
tools for company contact details and FAQ lookup. The built-in FAQ intentionally
contains starter/example content; replace it with information approved by your
company before serving real customers.

## Requirements

- Python 3.11 or 3.12
- An OpenAI API key to run the live chatbot

## Setup

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set `OPENAI_API_KEY` in `.env`. Update `COMPANY_NAME`, `SUPPORT_EMAIL`, and the
FAQ entries in `app/tools.py` with verified company information. Never commit
the `.env` file or put real credentials in source control.

## Run

```powershell
python -c "from dotenv import load_dotenv; load_dotenv(); from app.agent import ask_company_chatbot; print(ask_company_chatbot('What are your support hours?'))"
```

From the repository root, start the HTTP API with:

```powershell
python -m uvicorn app.main:app --reload
```

You can also start it directly with `python .\app\main.py`.

Check `GET /health` for `{"status":"ok"}`. Send a question to `POST /chat`
with JSON such as `{"question":"What are your support hours?"}`; the response
contains the chatbot answer in an `answer` field. Interactive API docs are
available at `/docs`.

The agent reports when an answer is not configured instead of inventing company
policies or product details. The current tools are read-only and do not create
support tickets or perform account actions.

## Test and lint

```powershell
python -m pytest
python -m ruff check .
python -m mypy
```

The golden trajectory evaluations use a scripted model, so tests run offline
and do not need an API key.
