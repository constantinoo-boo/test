from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from minilang import ast


class RuntimeError(Exception):
    pass


class ReturnSignal(Exception):
    def __init__(self, value: Any) -> None:
        self.value = value


@dataclass
class Environment:
    values: dict[str, Any]
    parent: "Environment | None" = None

    def define(self, name: str, value: Any) -> None:
        self.values[name] = value

    def assign(self, name: str, value: Any) -> None:
        if name in self.values:
            self.values[name] = value
            return
        if self.parent:
            self.parent.assign(name, value)
            return
        raise RuntimeError(f"Undefined variable '{name}'.")

    def get(self, name: str) -> Any:
        if name in self.values:
            return self.values[name]
        if self.parent:
            return self.parent.get(name)
        raise RuntimeError(f"Undefined variable '{name}'.")


@dataclass
class Function:
    name: str
    params: list[str]
    body: ast.BlockStmt
    closure: Environment

    def call(self, interpreter: "Interpreter", arguments: list[Any]) -> Any:
        if len(arguments) != len(self.params):
            raise RuntimeError(
                f"Function '{self.name}' expects {len(self.params)} arguments, got {len(arguments)}."
            )
        env = Environment({}, parent=self.closure)
        for param, arg in zip(self.params, arguments, strict=True):
            env.define(param, arg)
        try:
            interpreter.execute_block(self.body.statements, env)
        except ReturnSignal as signal:
            return signal.value
        return None


class Interpreter(ast.ExprVisitor, ast.StmtVisitor):
    def __init__(self, stdout: Callable[[str], None] | None = None) -> None:
        self.globals = Environment({})
        self.environment = self.globals
        self.stdout = stdout or (lambda msg: print(msg))
        self._install_builtins()

    def interpret(self, statements: list[ast.Stmt]) -> None:
        for stmt in statements:
            stmt.accept(self)

    def _install_builtins(self) -> None:
        self.globals.define("clock", lambda: __import__("time").time())
        self.globals.define("len", lambda value: len(value))
        self.globals.define("to_number", lambda value: float(value))
        self.globals.define("to_string", lambda value: str(value))

    def execute_block(self, statements: list[ast.Stmt], env: Environment) -> None:
        previous = self.environment
        try:
            self.environment = env
            for stmt in statements:
                stmt.accept(self)
        finally:
            self.environment = previous

    def visit_expression_stmt(self, stmt: ast.ExpressionStmt) -> None:
        self._evaluate(stmt.expression)

    def visit_print_stmt(self, stmt: ast.PrintStmt) -> None:
        value = self._evaluate(stmt.expression)
        self.stdout(self._stringify(value))

    def visit_let_stmt(self, stmt: ast.LetStmt) -> None:
        value = self._evaluate(stmt.initializer)
        self.environment.define(stmt.name, value)

    def visit_block_stmt(self, stmt: ast.BlockStmt) -> None:
        self.execute_block(stmt.statements, Environment({}, parent=self.environment))

    def visit_if_stmt(self, stmt: ast.IfStmt) -> None:
        if self._is_truthy(self._evaluate(stmt.condition)):
            stmt.then_branch.accept(self)
        elif stmt.else_branch:
            stmt.else_branch.accept(self)

    def visit_while_stmt(self, stmt: ast.WhileStmt) -> None:
        while self._is_truthy(self._evaluate(stmt.condition)):
            stmt.body.accept(self)

    def visit_function_stmt(self, stmt: ast.FunctionStmt) -> None:
        function = Function(stmt.name, stmt.params, stmt.body, self.environment)
        self.environment.define(stmt.name, function)

    def visit_return_stmt(self, stmt: ast.ReturnStmt) -> None:
        value = None
        if stmt.value is not None:
            value = self._evaluate(stmt.value)
        raise ReturnSignal(value)

    def visit_literal(self, expr: ast.Literal) -> Any:
        return expr.value

    def visit_variable(self, expr: ast.Variable) -> Any:
        return self.environment.get(expr.name)

    def visit_assign(self, expr: ast.Assign) -> Any:
        value = self._evaluate(expr.value)
        self.environment.assign(expr.name, value)
        return value

    def visit_unary(self, expr: ast.Unary) -> Any:
        right = self._evaluate(expr.right)
        if expr.operator == "-":
            return -self._to_number(right)
        if expr.operator == "not":
            return not self._is_truthy(right)
        raise RuntimeError(f"Unknown unary operator {expr.operator!r}.")

    def visit_binary(self, expr: ast.Binary) -> Any:
        left = self._evaluate(expr.left)
        right = self._evaluate(expr.right)
        op = expr.operator
        if op == "+":
            if isinstance(left, str) or isinstance(right, str):
                return str(left) + str(right)
            return self._to_number(left) + self._to_number(right)
        if op == "-":
            return self._to_number(left) - self._to_number(right)
        if op == "*":
            return self._to_number(left) * self._to_number(right)
        if op == "/":
            return self._to_number(left) / self._to_number(right)
        if op == "%":
            return self._to_number(left) % self._to_number(right)
        if op == "==":
            return left == right
        if op == "!=":
            return left != right
        if op == ">":
            return self._to_number(left) > self._to_number(right)
        if op == ">=":
            return self._to_number(left) >= self._to_number(right)
        if op == "<":
            return self._to_number(left) < self._to_number(right)
        if op == "<=":
            return self._to_number(left) <= self._to_number(right)
        raise RuntimeError(f"Unknown operator {op!r}.")

    def visit_logical(self, expr: ast.Logical) -> Any:
        left = self._evaluate(expr.left)
        if expr.operator == "or":
            if self._is_truthy(left):
                return left
        elif expr.operator == "and":
            if not self._is_truthy(left):
                return left
        else:
            raise RuntimeError(f"Unknown logical operator {expr.operator!r}.")
        return self._evaluate(expr.right)

    def visit_call(self, expr: ast.Call) -> Any:
        callee = self._evaluate(expr.callee)
        arguments = [self._evaluate(arg) for arg in expr.arguments]
        if isinstance(callee, Function):
            return callee.call(self, arguments)
        if callable(callee):
            try:
                return callee(*arguments)
            except TypeError as exc:
                raise RuntimeError(str(exc)) from exc
        raise RuntimeError("Can only call functions or built-ins.")

    def _evaluate(self, expr: ast.Expr) -> Any:
        return expr.accept(self)

    def _is_truthy(self, value: Any) -> bool:
        return bool(value)

    def _to_number(self, value: Any) -> float:
        if isinstance(value, (int, float)):
            return float(value)
        raise RuntimeError(f"Expected number, got {type(value).__name__}.")

    def _stringify(self, value: Any) -> str:
        if value is None:
            return "nil"
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)
