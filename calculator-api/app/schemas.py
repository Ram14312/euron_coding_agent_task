from datetime import datetime
from typing import Any

from pydantic import BaseModel, field_validator


class NumberInput(BaseModel):
    a: float
    b: float

    @field_validator("a", "b", mode="before")
    @classmethod
    def reject_non_numeric(cls, v: Any) -> float:
        if isinstance(v, bool):
            raise ValueError("Booleans are not valid numeric inputs")
        if not isinstance(v, (int, float)):
            raise ValueError(f"Expected a number, got {type(v).__name__}")
        import math

        if math.isnan(v) or math.isinf(v):
            raise ValueError("NaN and Infinity are not allowed")
        return float(v)


class ExpressionInput(BaseModel):
    expression: str

    @field_validator("expression")
    @classmethod
    def validate_expression_not_empty(cls, v: str) -> str:
        if not v or not v.strip():
            raise ValueError("Expression cannot be empty")
        return v.strip()


class ArithmeticResponse(BaseModel):
    operation: str
    a: float
    b: float
    result: float


class ExpressionResponse(BaseModel):
    expression: str
    result: float


class HistoryEntry(BaseModel):
    operation: str
    a: float | None = None
    b: float | None = None
    result: float
    timestamp: str
    expression: str | None = None


class HistoryResponse(BaseModel):
    count: int
    history: list[HistoryEntry]


class HealthResponse(BaseModel):
    status: str
    message: str
