from __future__ import annotations

from minilang.token import KEYWORDS, Token, TokenType


class LexerError(Exception):
    pass


class Lexer:
    def __init__(self, source: str) -> None:
        self.source = source
        self.start = 0
        self.current = 0
        self.line = 1
        self.column = 1

    def tokens(self) -> list[Token]:
        tokens: list[Token] = []
        while not self._is_at_end():
            self.start = self.current
            token = self._scan_token()
            if token is not None:
                tokens.append(token)
        tokens.append(Token(TokenType.EOF, "", self.line, self.column))
        return tokens

    def _scan_token(self) -> Token | None:
        c = self._advance()
        if c in " \r\t":
            return None
        if c == "\n":
            self.line += 1
            self.column = 1
            return None
        if c == "+":
            return self._make(TokenType.PLUS)
        if c == "-":
            return self._make(TokenType.MINUS)
        if c == "*":
            return self._make(TokenType.STAR)
        if c == "/":
            if self._match("/"):
                self._consume_comment()
                return None
            return self._make(TokenType.SLASH)
        if c == "%":
            return self._make(TokenType.PERCENT)
        if c == "=":
            return self._make(TokenType.EQ_EQ if self._match("=") else TokenType.EQ)
        if c == "!":
            if self._match("="):
                return self._make(TokenType.BANG_EQ)
            raise self._error("Unexpected '!'. Did you mean '!='?")
        if c == "<":
            return self._make(TokenType.LT_EQ if self._match("=") else TokenType.LT)
        if c == ">":
            return self._make(TokenType.GT_EQ if self._match("=") else TokenType.GT)
        if c == "(":
            return self._make(TokenType.LPAREN)
        if c == ")":
            return self._make(TokenType.RPAREN)
        if c == "{":
            return self._make(TokenType.LBRACE)
        if c == "}":
            return self._make(TokenType.RBRACE)
        if c == ",":
            return self._make(TokenType.COMMA)
        if c == ";":
            return self._make(TokenType.SEMICOLON)
        if c == '"':
            return self._string()
        if c.isdigit():
            return self._number()
        if c.isalpha() or c == "_":
            return self._identifier()
        raise self._error(f"Unexpected character {c!r}.")

    def _consume_comment(self) -> None:
        while not self._is_at_end() and self._peek() != "\n":
            self._advance()

    def _string(self) -> Token:
        while not self._is_at_end() and self._peek() != '"':
            if self._peek() == "\n":
                self.line += 1
                self.column = 1
            self._advance()
        if self._is_at_end():
            raise self._error("Unterminated string literal.")
        self._advance()
        value = self.source[self.start + 1 : self.current - 1]
        return self._make(TokenType.STRING, value)

    def _number(self) -> Token:
        while self._peek().isdigit():
            self._advance()
        if self._peek() == "." and self._peek_next().isdigit():
            self._advance()
            while self._peek().isdigit():
                self._advance()
        return self._make(TokenType.NUMBER, self.source[self.start : self.current])

    def _identifier(self) -> Token:
        while self._peek().isalnum() or self._peek() == "_":
            self._advance()
        text = self.source[self.start : self.current]
        token_type = KEYWORDS.get(text, TokenType.IDENT)
        return self._make(token_type)

    def _make(self, token_type: TokenType, lexeme: str | None = None) -> Token:
        if lexeme is None:
            lexeme = self.source[self.start : self.current]
        return Token(token_type, lexeme, self.line, self.column)

    def _advance(self) -> str:
        self.current += 1
        char = self.source[self.current - 1]
        self.column += 1
        return char

    def _match(self, expected: str) -> bool:
        if self._is_at_end():
            return False
        if self.source[self.current] != expected:
            return False
        self.current += 1
        self.column += 1
        return True

    def _peek(self) -> str:
        if self._is_at_end():
            return "\0"
        return self.source[self.current]

    def _peek_next(self) -> str:
        if self.current + 1 >= len(self.source):
            return "\0"
        return self.source[self.current + 1]

    def _is_at_end(self) -> bool:
        return self.current >= len(self.source)

    def _error(self, message: str) -> LexerError:
        return LexerError(f"[Line {self.line}] {message}")
