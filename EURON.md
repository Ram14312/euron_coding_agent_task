# FastAPI Calculator API

Python FastAPI calculator with safe expression parsing, Pydantic validation, in-memory history, and a web UI.

## Commands
```
pip install -r calculator-api/requirements.txt
cd calculator-api && python -m pytest tests/ -v          # 54 tests
cd calculator-api && uvicorn app.main:app --reload       # localhost:8000
cd calculator-api && docker compose up --build            # containerised
```

## Layout
```
calculator-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app, endpoints, CORS, UI mount
│   ├── schemas.py           # Pydantic models (NumberInput, ExpressionInput, responses)
│   ├── calculator.py        # add/subtract/multiply/divide/power
│   └── expression_parser.py # AST-based safe evaluator (no eval/exec)
├── tests/
│   ├── test_health.py       # 1 test
│   ├── test_operations.py   # 18 tests
│   ├── test_calculate.py    # 21 tests
│   └── test_history.py      # 8 tests
├── ui/
│   └── index.html           # Single-page UI (served at /ui/)
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Conventions
- **Expression parser**: `ast.parse` + `ast.NodeVisitor`; rejects calls, attributes, imports, variables, complex results. Max 1000 chars, depth 20.
- **History**: `deque(maxlen=20)`, `appendleft` for newest-first. Successful calculations only.
- **Validation**: Pydantic rejects bool, NaN, Infinity, strings as numbers. Division by zero → HTTP 400.
- **CORS**: `CORSMiddleware` with `allow_origins=["*"]` on all endpoints.
- **Docker**: `python:3.11-slim` base, uvicorn on `0.0.0.0:8000`. Port mapping `8000:8000`.
- **Tests**: pytest + httpx via FastAPI TestClient. Run from `calculator-api/` directory.
- **UI**: Served at `/ui/` via `StaticFiles` mount; calls `http://localhost:8000` endpoints.
