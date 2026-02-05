from __future__ import annotations

from dataclasses import dataclass

from minilang import ast
from minilang.token import Token, TokenType


class ParserError(Exception):
    pass


@dataclass
class ParseResult:
    statements: list[ast.Stmt]


class Parser:
    def __init__(self, tokens: list[Token]) -> None:
        self.tokens = tokens
        self.current = 0

    def parse(self) -> ParseResult:
        statements: list[ast.Stmt] = []
        while not self._is_at_end():
            statements.append(self._declaration())
        return ParseResult(statements)

    def _declaration(self) -> ast.Stmt:
        if self._match(TokenType.LET):
            return self._let_declaration()
        if self._match(TokenType.FN):
            return self._function_declaration()
        return self._statement()

    def _let_declaration(self) -> ast.Stmt:
        name = self._consume(TokenType.IDENT, "Expect variable name.")
        self._consume(TokenType.EQ, "Expect '=' after variable name.")
        initializer = self._expression()
        self._consume(TokenType.SEMICOLON, "Expect ';' after variable declaration.")
        return ast.LetStmt(name.lexeme, initializer)

    def _function_declaration(self) -> ast.Stmt:
        name = self._consume(TokenType.IDENT, "Expect function name.")
        self._consume(TokenType.LPAREN, "Expect '(' after function name.")
        params = []
        if not self._check(TokenType.RPAREN):
            while True:
                param = self._consume(TokenType.IDENT, "Expect parameter name.")
                params.append(param.lexeme)
                if not self._match(TokenType.COMMA):
                    break
        self._consume(TokenType.RPAREN, "Expect ')' after parameters.")
        body = self._block()
        return ast.FunctionStmt(name.lexeme, params, body)

    def _statement(self) -> ast.Stmt:
        if self._match(TokenType.PRINT):
            return self._print_statement()
        if self._match(TokenType.IF):
            return self._if_statement()
        if self._match(TokenType.WHILE):
            return self._while_statement()
        if self._match(TokenType.RETURN):
            return self._return_statement()
        if self._match(TokenType.LBRACE):
            return self._finish_block()
        return self._expression_statement()

    def _print_statement(self) -> ast.Stmt:
        self._consume(TokenType.LPAREN, "Expect '(' after 'print'.")
        expr = self._expression()
        self._consume(TokenType.RPAREN, "Expect ')' after expression.")
        self._consume(TokenType.SEMICOLON, "Expect ';' after print statement.")
        return ast.PrintStmt(expr)

    def _if_statement(self) -> ast.Stmt:
        self._consume(TokenType.LPAREN, "Expect '(' after 'if'.")
        condition = self._expression()
        self._consume(TokenType.RPAREN, "Expect ')' after condition.")
        then_branch = self._block()
        else_branch = None
        if self._match(TokenType.ELSE):
            else_branch = self._block()
        return ast.IfStmt(condition, then_branch, else_branch)

    def _while_statement(self) -> ast.Stmt:
        self._consume(TokenType.LPAREN, "Expect '(' after 'while'.")
        condition = self._expression()
        self._consume(TokenType.RPAREN, "Expect ')' after condition.")
        body = self._block()
        return ast.WhileStmt(condition, body)

    def _return_statement(self) -> ast.Stmt:
        value = None
        if not self._check(TokenType.SEMICOLON):
            value = self._expression()
        self._consume(TokenType.SEMICOLON, "Expect ';' after return value.")
        return ast.ReturnStmt(value)

    def _block(self) -> ast.BlockStmt:
        self._consume(TokenType.LBRACE, "Expect '{' to start block.")
        return self._finish_block()

    def _finish_block(self) -> ast.BlockStmt:
        statements: list[ast.Stmt] = []
        while not self._check(TokenType.RBRACE) and not self._is_at_end():
            statements.append(self._declaration())
        self._consume(TokenType.RBRACE, "Expect '}' after block.")
        return ast.BlockStmt(statements)

    def _expression_statement(self) -> ast.Stmt:
        expr = self._expression()
        self._consume(TokenType.SEMICOLON, "Expect ';' after expression.")
        return ast.ExpressionStmt(expr)

    def _expression(self) -> ast.Expr:
        return self._assignment()

    def _assignment(self) -> ast.Expr:
        expr = self._or()
        if self._match(TokenType.EQ):
            equals = self._previous()
            value = self._assignment()
            if isinstance(expr, ast.Variable):
                return ast.Assign(expr.name, value)
            raise self._error(equals, "Invalid assignment target.")
        return expr

    def _or(self) -> ast.Expr:
        expr = self._and()
        while self._match(TokenType.OR):
            operator = self._previous().lexeme
            right = self._and()
            expr = ast.Logical(expr, operator, right)
        return expr

    def _and(self) -> ast.Expr:
        expr = self._equality()
        while self._match(TokenType.AND):
            operator = self._previous().lexeme
            right = self._equality()
            expr = ast.Logical(expr, operator, right)
        return expr

    def _equality(self) -> ast.Expr:
        expr = self._comparison()
        while self._match(TokenType.EQ_EQ, TokenType.BANG_EQ):
            operator = self._previous().lexeme
            right = self._comparison()
            expr = ast.Binary(expr, operator, right)
        return expr

    def _comparison(self) -> ast.Expr:
        expr = self._term()
        while self._match(TokenType.GT, TokenType.GT_EQ, TokenType.LT, TokenType.LT_EQ):
            operator = self._previous().lexeme
            right = self._term()
            expr = ast.Binary(expr, operator, right)
        return expr

    def _term(self) -> ast.Expr:
        expr = self._factor()
        while self._match(TokenType.PLUS, TokenType.MINUS):
            operator = self._previous().lexeme
            right = self._factor()
            expr = ast.Binary(expr, operator, right)
        return expr

    def _factor(self) -> ast.Expr:
        expr = self._unary()
        while self._match(TokenType.STAR, TokenType.SLASH, TokenType.PERCENT):
            operator = self._previous().lexeme
            right = self._unary()
            expr = ast.Binary(expr, operator, right)
        return expr

    def _unary(self) -> ast.Expr:
        if self._match(TokenType.NOT, TokenType.MINUS):
            operator = self._previous().lexeme
            right = self._unary()
            return ast.Unary(operator, right)
        return self._call()

    def _call(self) -> ast.Expr:
        expr = self._primary()
        while self._match(TokenType.LPAREN):
            arguments = []
            if not self._check(TokenType.RPAREN):
                while True:
                    arguments.append(self._expression())
                    if not self._match(TokenType.COMMA):
                        break
            self._consume(TokenType.RPAREN, "Expect ')' after arguments.")
            expr = ast.Call(expr, arguments)
        return expr

    def _primary(self) -> ast.Expr:
        if self._match(TokenType.FALSE):
            return ast.Literal(False)
        if self._match(TokenType.TRUE):
            return ast.Literal(True)
        if self._match(TokenType.NUMBER):
            return ast.Literal(float(self._previous().lexeme))
        if self._match(TokenType.STRING):
            return ast.Literal(self._previous().lexeme)
        if self._match(TokenType.IDENT):
            return ast.Variable(self._previous().lexeme)
        if self._match(TokenType.LPAREN):
            expr = self._expression()
            self._consume(TokenType.RPAREN, "Expect ')' after expression.")
            return expr
        raise self._error(self._peek(), "Expect expression.")

    def _match(self, *types: TokenType) -> bool:
        for token_type in types:
            if self._check(token_type):
                self._advance()
                return True
        return False

    def _check(self, token_type: TokenType) -> bool:
        if self._is_at_end():
            return False
        return self._peek().type == token_type

    def _advance(self) -> Token:
        if not self._is_at_end():
            self.current += 1
        return self._previous()

    def _is_at_end(self) -> bool:
        return self._peek().type == TokenType.EOF

    def _peek(self) -> Token:
        return self.tokens[self.current]

    def _previous(self) -> Token:
        return self.tokens[self.current - 1]

    def _consume(self, token_type: TokenType, message: str) -> Token:
        if self._check(token_type):
            return self._advance()
        raise self._error(self._peek(), message)

    def _error(self, token: Token, message: str) -> ParserError:
        where = "at end" if token.type == TokenType.EOF else f"at '{token.lexeme}'"
        return ParserError(f"[Line {token.line}] Error {where}: {message}")
