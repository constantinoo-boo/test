from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


class ExprVisitor(Protocol):
    def visit_literal(self, expr: "Literal") -> Any: ...
    def visit_variable(self, expr: "Variable") -> Any: ...
    def visit_assign(self, expr: "Assign") -> Any: ...
    def visit_unary(self, expr: "Unary") -> Any: ...
    def visit_binary(self, expr: "Binary") -> Any: ...
    def visit_logical(self, expr: "Logical") -> Any: ...
    def visit_call(self, expr: "Call") -> Any: ...


class StmtVisitor(Protocol):
    def visit_expression_stmt(self, stmt: "ExpressionStmt") -> Any: ...
    def visit_print_stmt(self, stmt: "PrintStmt") -> Any: ...
    def visit_let_stmt(self, stmt: "LetStmt") -> Any: ...
    def visit_block_stmt(self, stmt: "BlockStmt") -> Any: ...
    def visit_if_stmt(self, stmt: "IfStmt") -> Any: ...
    def visit_while_stmt(self, stmt: "WhileStmt") -> Any: ...
    def visit_function_stmt(self, stmt: "FunctionStmt") -> Any: ...
    def visit_return_stmt(self, stmt: "ReturnStmt") -> Any: ...


class Expr:
    def accept(self, visitor: ExprVisitor) -> Any:
        raise NotImplementedError


class Stmt:
    def accept(self, visitor: StmtVisitor) -> Any:
        raise NotImplementedError


@dataclass(frozen=True)
class Literal(Expr):
    value: Any

    def accept(self, visitor: ExprVisitor) -> Any:
        return visitor.visit_literal(self)


@dataclass(frozen=True)
class Variable(Expr):
    name: str

    def accept(self, visitor: ExprVisitor) -> Any:
        return visitor.visit_variable(self)


@dataclass(frozen=True)
class Assign(Expr):
    name: str
    value: Expr

    def accept(self, visitor: ExprVisitor) -> Any:
        return visitor.visit_assign(self)


@dataclass(frozen=True)
class Unary(Expr):
    operator: str
    right: Expr

    def accept(self, visitor: ExprVisitor) -> Any:
        return visitor.visit_unary(self)


@dataclass(frozen=True)
class Binary(Expr):
    left: Expr
    operator: str
    right: Expr

    def accept(self, visitor: ExprVisitor) -> Any:
        return visitor.visit_binary(self)


@dataclass(frozen=True)
class Logical(Expr):
    left: Expr
    operator: str
    right: Expr

    def accept(self, visitor: ExprVisitor) -> Any:
        return visitor.visit_logical(self)


@dataclass(frozen=True)
class Call(Expr):
    callee: Expr
    arguments: list[Expr]

    def accept(self, visitor: ExprVisitor) -> Any:
        return visitor.visit_call(self)


@dataclass(frozen=True)
class ExpressionStmt(Stmt):
    expression: Expr

    def accept(self, visitor: StmtVisitor) -> Any:
        return visitor.visit_expression_stmt(self)


@dataclass(frozen=True)
class PrintStmt(Stmt):
    expression: Expr

    def accept(self, visitor: StmtVisitor) -> Any:
        return visitor.visit_print_stmt(self)


@dataclass(frozen=True)
class LetStmt(Stmt):
    name: str
    initializer: Expr

    def accept(self, visitor: StmtVisitor) -> Any:
        return visitor.visit_let_stmt(self)


@dataclass(frozen=True)
class BlockStmt(Stmt):
    statements: list[Stmt]

    def accept(self, visitor: StmtVisitor) -> Any:
        return visitor.visit_block_stmt(self)


@dataclass(frozen=True)
class IfStmt(Stmt):
    condition: Expr
    then_branch: BlockStmt
    else_branch: BlockStmt | None

    def accept(self, visitor: StmtVisitor) -> Any:
        return visitor.visit_if_stmt(self)


@dataclass(frozen=True)
class WhileStmt(Stmt):
    condition: Expr
    body: BlockStmt

    def accept(self, visitor: StmtVisitor) -> Any:
        return visitor.visit_while_stmt(self)


@dataclass(frozen=True)
class FunctionStmt(Stmt):
    name: str
    params: list[str]
    body: BlockStmt

    def accept(self, visitor: StmtVisitor) -> Any:
        return visitor.visit_function_stmt(self)


@dataclass(frozen=True)
class ReturnStmt(Stmt):
    value: Expr | None

    def accept(self, visitor: StmtVisitor) -> Any:
        return visitor.visit_return_stmt(self)
