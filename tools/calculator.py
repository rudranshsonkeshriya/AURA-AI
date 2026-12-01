
import ast
import operator
import math

from pydantic import BaseModel, Field, ConfigDict


class CalculatorInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    expression: str = Field(
        min_length=1,
        max_length=200,
        description="Mathematical expression to calculate"
    )


OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow
}


def validate_number(value):
    if type(value) not in (int, float):
        raise ValueError("Only real numbers are supported.")

    if abs(value) > 1e100 or not math.isfinite(value):
        raise ValueError("Number exceeds supported limits.")

    return value


def evaluate_node(node):

    if isinstance(node, ast.Constant):
        return validate_number(node.value)

    if isinstance(node, ast.BinOp):

        operation = OPERATORS.get(type(node.op))

        if operation is None:
            raise ValueError("Unsupported operator.")

        left = evaluate_node(node.left)
        right = evaluate_node(node.right)

        if isinstance(node.op, ast.Pow):
            if abs(right) > 100:
                raise ValueError("Exponent is too large.")

        return validate_number(operation(left, right))

    if isinstance(node, ast.UnaryOp):

        value = evaluate_node(node.operand)

        if isinstance(node.op, ast.UAdd):
            return value

        if isinstance(node.op, ast.USub):
            return -value

    raise ValueError("Unsupported mathematical expression.")


def calculate(expression: str):

    try:
        validated = CalculatorInput(expression=expression)

        expression = validated.expression.replace("^", "**")

        tree = ast.parse(expression, mode="eval")

        if sum(1 for _ in ast.walk(tree)) > 100:
            raise ValueError("Expression is too complex.")

        result = evaluate_node(tree.body)

        return {
            "success": True,
            "expression": expression,
            "result": result
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
