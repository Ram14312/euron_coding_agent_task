"""Safe mathematical expression parser using Python's ast module.

This module evaluates mathematical expressions WITHOUT using eval() or exec().
It parses expressions using the ast module and only allows safe operations.
"""

import ast
import math
from typing import Any

MAX_EXPRESSION_LENGTH = 500
MAX_NESTING_DEPTH = 20
MAX_POWER_BASE = 1e6
MAX_POWER_EXPONENT = 1e6


class ExpressionError(Exception):
    """Raised when an expression cannot be safely evaluated."""
    pass


class _SafeExpressionVisitor(ast.NodeVisitor):
    """Walks the AST of a mathematical expression and evaluates it safely.

    Only allows:
    - Numeric literals (int, float)
    - Binary operators: +, -, *, /, **
    - Unary operators: +, -
    - Parentheses (implicit in AST structure)
    """

    def __init__(self) -> None:
        self._depth = 0

    def _check_depth(self) -> None:
        self._depth += 1
        if self._depth > MAX_NESTING_DEPTH:
            raise ExpressionError(
                f"Expression nesting depth exceeds maximum of {MAX_NESTING_DEPTH}"
            )

    def visit_Num(self, node: ast.Num) -> float:  # type: ignore[name-defined]
        """Handle numeric literals (Python < 3.8 compatibility path)."""
        value = node.n
        if not isinstance(value, (int, float)):
            raise ExpressionError(f"Unsupported numeric type: {type(value).__name__}")
        if isinstance(value, bool):
            raise ExpressionError("Booleans are not allowed in expressions")
        if math.isnan(value) or math.isinf(value):
            raise ExpressionError("NaN and Infinity are not allowed")
        return float(value)

    def visit_Constant(self, node: ast.Constant) -> float:
        """Handle constant literals (Python 3.8+)."""
        value = node.value
        if not isinstance(value, (int, float)):
            raise ExpressionError(
                f"Unsupported constant type: {type(value).__name__}"
            )
        if isinstance(value, bool):
            raise ExpressionError("Booleans are not allowed in expressions")
        if math.isnan(value) or math.isinf(value):
            raise ExpressionError("NaN and Infinity are not allowed")
        return float(value)

    def visit_BinOp(self, node: ast.BinOp) -> float:
        """Handle binary operations: a + b, a * b, a ** b, etc."""
        self._check_depth()
        left: Any = self.visit(node.left)
        right: Any = self.visit(node.right)

        if isinstance(node.op, ast.Add):
            return left + right
        elif isinstance(node.op, ast.Sub):
            return left - right
        elif isinstance(node.op, ast.Mult):
            return left * right
        elif isinstance(node.op, ast.Div):
            if right == 0:
                raise ExpressionError("Division by zero")
            return left / right
        elif isinstance(node.op, ast.Pow):
            # Prevent excessive computation
            if abs(left) > MAX_POWER_BASE or abs(right) > MAX_POWER_EXPONENT:
                raise ExpressionError(
                    f"Exponentiation values too large (base: {left}, exponent: {right})"
                )
            result = left ** right
            if math.isnan(result) or math.isinf(result):
                raise ExpressionError(
                    "Result of exponentiation is too large or invalid"
                )
            return result
        else:
            raise ExpressionError(
                f"Unsupported operator: {type(node.op).__name__}"
            )

    def visit_UnaryOp(self, node: ast.UnaryOp) -> float:
        """Handle unary operations: -x, +x."""
        self._check_depth()
        operand: Any = self.visit(node.operand)

        if isinstance(node.op, ast.UAdd):
            return operand
        elif isinstance(node.op, ast.USub):
            return -operand
        else:
            raise ExpressionError(
                f"Unsupported unary operator: {type(node.op).__name__}"
            )

    def generic_visit(self, node: ast.AST) -> Any:
        """Override generic_visit to reject unsupported node types."""
        raise ExpressionError(
            f"Unsupported expression element: {type(node).__name__}"
        )


def evaluate_expression(expression: str) -> float:
    """Safely evaluate a mathematical expression string.

    Args:
        expression: A string containing a mathematical expression.

    Returns:
        The numeric result of evaluating the expression.

    Raises:
        ExpressionError: If the expression is invalid, unsafe, or too complex.
    """
    if not expression or not expression.strip():
        raise ExpressionError("Empty expression")

    expression = expression.strip()

    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise ExpressionError(
            f"Expression too long (max {MAX_EXPRESSION_LENGTH} characters)"
        )

    try:
        tree = ast.parse(expression, mode="eval", filename="<expression>")
    except SyntaxError as e:
        raise ExpressionError(f"Syntax error in expression: {e}")

    if not isinstance(tree, ast.Expression):
        raise ExpressionError("Invalid expression structure")

    visitor = _SafeExpressionVisitor()
    try:
        result = visitor.visit(tree.body)
    except ExpressionError:
        raise
    except Exception as e:
        raise ExpressionError(f"Error evaluating expression: {e}")

    if isinstance(result, complex):
        raise ExpressionError("Complex results are not supported")

    if not isinstance(result, (int, float)):
        raise ExpressionError(
            f"Unexpected result type: {type(result).__name__}"
        )

    if math.isnan(result) or math.isinf(result):
        raise ExpressionError("Result is NaN or Infinity")

    return float(result)
