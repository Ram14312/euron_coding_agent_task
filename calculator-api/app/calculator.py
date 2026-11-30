"""Arithmetic business logic for the calculator API."""

import math


def add(a: float, b: float) -> float:
    return a + b


def subtract(a: float, b: float) -> float:
    return a - b


def multiply(a: float, b: float) -> float:
    return a * b


def divide(a: float, b: float) -> float:
    if b == 0:
        raise ZeroDivisionError("Division by zero")
    return a / b


def power(a: float, b: float) -> float:
    result = a ** b
    if isinstance(result, complex):
        raise ValueError("Complex results are not supported")
    if math.isnan(result) or math.isinf(result):
        raise ValueError("Result is too large or invalid")
    return result
