"""FastAPI calculator application with endpoints for arithmetic, expression evaluation, and history."""

from collections import deque
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app import calculator
from app.expression_parser import ExpressionError, evaluate_expression
from app.schemas import (
    ArithmeticResponse,
    ExpressionInput,
    ExpressionResponse,
    HealthResponse,
    HistoryEntry,
    HistoryResponse,
    NumberInput,
)

app = FastAPI(title="Calculator API", description="A safe calculator API with FastAPI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the UI from the ui/ folder
ui_path = Path(__file__).parent.parent / "ui"
if ui_path.is_dir():
    app.mount("/ui", StaticFiles(directory=str(ui_path), html=True), name="ui")

# In-memory history: bounded deque keeping the latest 20 successful calculations
_history: deque[HistoryEntry] = deque(maxlen=20)


def _add_to_history(entry: HistoryEntry) -> None:
    """Add a calculation to the in-memory history (newest first when retrieved)."""
    _history.appendleft(entry)


@app.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="healthy", message="Calculator API is running")


@app.post("/add", response_model=ArithmeticResponse)
async def add(body: NumberInput) -> ArithmeticResponse:
    result = calculator.add(body.a, body.b)
    _add_to_history(
        HistoryEntry(
            operation="add",
            a=body.a,
            b=body.b,
            result=result,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
    )
    return ArithmeticResponse(operation="add", a=body.a, b=body.b, result=result)


@app.post("/subtract", response_model=ArithmeticResponse)
async def subtract(body: NumberInput) -> ArithmeticResponse:
    result = calculator.subtract(body.a, body.b)
    _add_to_history(
        HistoryEntry(
            operation="subtract",
            a=body.a,
            b=body.b,
            result=result,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
    )
    return ArithmeticResponse(operation="subtract", a=body.a, b=body.b, result=result)


@app.post("/multiply", response_model=ArithmeticResponse)
async def multiply(body: NumberInput) -> ArithmeticResponse:
    result = calculator.multiply(body.a, body.b)
    _add_to_history(
        HistoryEntry(
            operation="multiply",
            a=body.a,
            b=body.b,
            result=result,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
    )
    return ArithmeticResponse(operation="multiply", a=body.a, b=body.b, result=result)


@app.post("/divide", response_model=ArithmeticResponse)
async def divide(body: NumberInput) -> ArithmeticResponse:
    try:
        result = calculator.divide(body.a, body.b)
    except ZeroDivisionError:
        raise HTTPException(status_code=400, detail="Division by zero")
    _add_to_history(
        HistoryEntry(
            operation="divide",
            a=body.a,
            b=body.b,
            result=result,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
    )
    return ArithmeticResponse(operation="divide", a=body.a, b=body.b, result=result)


@app.post("/power", response_model=ArithmeticResponse)
async def power(body: NumberInput) -> ArithmeticResponse:
    try:
        result = calculator.power(body.a, body.b)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    _add_to_history(
        HistoryEntry(
            operation="power",
            a=body.a,
            b=body.b,
            result=result,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
    )
    return ArithmeticResponse(operation="power", a=body.a, b=body.b, result=result)


@app.post("/calculate", response_model=ExpressionResponse)
async def calculate(body: ExpressionInput) -> ExpressionResponse:
    try:
        result = evaluate_expression(body.expression)
    except ExpressionError as e:
        raise HTTPException(status_code=400, detail=str(e))
    _add_to_history(
        HistoryEntry(
            operation="calculate",
            expression=body.expression,
            result=result,
            timestamp=datetime.now(timezone.utc).isoformat(),
        )
    )
    return ExpressionResponse(expression=body.expression, result=result)


@app.get("/history", response_model=HistoryResponse)
async def get_history() -> HistoryResponse:
    return HistoryResponse(
        count=len(_history),
        history=list(_history),
    )
