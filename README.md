# Support Ticket Assistant (RAG)

A small retrieval-augmented generation (RAG) service for IT support. You ask a question such as
*"My VPN does not connect from home"*, it finds the most similar past tickets and answers from
their resolutions, with the source tickets listed so every answer can be checked.

**Stack:** Python · FastAPI · SQLite (SQL) · scikit-learn · BM25 · optional sentence-transformers and a local LLM via Ollama · Docker · unittest

## How it works

```
question ──► retriever (BM25 / TF-IDF / embeddings) ──► top-k similar tickets from SQLite
                                                            │
                         answer + source tickets ◄── generator (local LLM or extractive)
```

1. **Data** - `data/generate_tickets.py` creates 600 fictional IT support tickets (10 issue types, 5 categories).
   Everything is invented, so the dataset can be shared freely.
2. **Storage** - tickets are loaded into **SQLite**; `/stats` reports ticket volume, average resolution time
   and high-priority counts with SQL `GROUP BY` queries.
3. **Retrieval** - three retrievers are implemented: TF-IDF on words, TF-IDF on character n-grams and
   **BM25** (written out step by step in `app/retriever.py`). Dense embeddings are added automatically if
   `sentence-transformers` is installed.
4. **Generation** - if `OLLAMA_MODEL` is set, a local LLM writes the answer from the retrieved tickets only.
   Without it, the assistant returns the resolution that most similar tickets share, so it runs with no model or API key.

## Choosing the retrieval setup

`evaluate.py` compares every retriever on two kinds of text (ticket title only, or title + resolution) using
40 hand-written questions that use different words than the tickets (e.g. *"my notebook takes ages to boot"*).

| Retriever | Fields | P@1 | P@3 | P@5 | MRR |
|---|---|---|---|---|---|
| **BM25** | **title + resolution** | **0.950** | **0.950** | **0.950** | **0.950** |
| TF-IDF (char n-grams) | title + resolution | 0.925 | 0.925 | 0.925 | 0.925 |
| TF-IDF (words) | title + resolution | 0.925 | 0.908 | 0.905 | 0.925 |
| BM25 | title | 0.800 | 0.808 | 0.800 | 0.808 |
| TF-IDF (char n-grams) | title | 0.800 | 0.800 | 0.800 | 0.800 |
| TF-IDF (words) | title | 0.800 | 0.800 | 0.790 | 0.800 |

*P@k = share of the top-k tickets with the right issue type; MRR = mean reciprocal rank of the first correct ticket.*

**Finding:** indexing the resolution text as well as the title raises precision from 0.80 to 0.95, because the
resolutions contain the words users actually type ("driver", "account", "mailbox"). BM25 on title + resolution
is therefore the default.

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt

python data/generate_tickets.py   # create the dataset
python evaluate.py                # compare retrieval setups
python -m unittest discover -s tests -v
uvicorn app.main:app --reload     # then open http://127.0.0.1:8000/docs
```

### With a local LLM (optional)

Install [Ollama](https://ollama.com), run `ollama pull llama3.2`, then start the API with
`OLLAMA_MODEL=llama3.2` set (Windows PowerShell: `$env:OLLAMA_MODEL="llama3.2"`).

### With Docker

```bash
docker build -t ticket-assistant .
docker run -p 8000:8000 ticket-assistant
```

## API

| Method | Path | What it does |
|---|---|---|
| GET | `/health` | status, active retriever, number of tickets |
| GET | `/search?q=...&k=5` | the k most similar tickets with scores |
| POST | `/ask` | `{"question": "...", "k": 5}` → answer + source tickets |
| GET | `/stats` | tickets per category and per month (SQL) |

## Project structure

```
app/        db.py (SQLite + SQL reports) · retriever.py · generator.py · service.py · main.py (FastAPI)
data/       generate_tickets.py · tickets.csv · eval_queries.csv
tests/      test_db.py · test_retrieval.py · test_evaluation.py · test_generator.py · test_api.py (16 tests)
evaluate.py · Dockerfile · requirements.txt
```

## Author

Abir Majumder - M.Sc. Web Engineering student, Technische Universität Chemnitz ·
[GitHub](https://github.com/AbirMajumder25) · [LinkedIn](https://www.linkedin.com/in/abir-majumder-633591213/)

License: MIT
