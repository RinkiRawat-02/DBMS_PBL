# backend/compiler/tokenizer.py  (replace the whole file with this)

from backend.token_types import TokenType, KEYWORDS
from backend.core.exceptions import TokenizerException

class Token:
    def __init__(self, type_, value, position):
        self.type = type_
        self.value = value
        self.position = position

    def to_dict(self):
        return {'type': self.type.name, 'value': self.value, 'position': self.position}


class Tokenizer:
    def __init__(self, query: str):
        self.query = query.upper()
        self.position = 0
        self.current_char = self.query[0] if query else None

    def advance(self):
        self.position += 1
        self.current_char = self.query[self.position] if self.position < len(self.query) else None

    def peek(self):
        pos = self.position + 1
        return self.query[pos] if pos < len(self.query) else None

    def skip_whitespace(self):
        while self.current_char and self.current_char.isspace():
            self.advance()

    def read_number(self):
        start = self.position
        num = ''
        while self.current_char and (self.current_char.isdigit() or self.current_char == '.'):
            num += self.current_char
            self.advance()
        return Token(TokenType.NUMBER, num, start)

    def read_string(self):
        start = self.position
        quote = self.current_char
        self.advance()
        val = ''
        while self.current_char and self.current_char != quote:
            val += self.current_char
            self.advance()
        self.advance()  # skip closing quote
        return Token(TokenType.STRING, val, start)

    def read_identifier(self):
        start = self.position
        ident = ''
        while self.current_char and (self.current_char.isalnum() or self.current_char == '_'):
            ident += self.current_char
            self.advance()
        typ = KEYWORDS.get(ident, TokenType.IDENTIFIER)
        return Token(typ, ident, start)

    def tokenize(self):
        tokens = []
        while self.current_char:
            self.skip_whitespace()
            if not self.current_char:
                break

            if self.current_char.isdigit():
                tokens.append(self.read_number())

            elif self.current_char in ("'", '"'):
                tokens.append(self.read_string())

            elif self.current_char.isalpha():
                tokens.append(self.read_identifier())

            elif self.current_char in ',.()*;':
                typ = (
                    TokenType.COMMA if self.current_char == ',' else
                    TokenType.DOT if self.current_char == '.' else
                    TokenType.LPAREN if self.current_char == '(' else
                    TokenType.RPAREN if self.current_char == ')' else
                    TokenType.SEMICOLON if self.current_char == ';' else
                    TokenType.STAR
                )
                tokens.append(Token(typ, self.current_char, self.position))
                self.advance()

            elif self.current_char in '+-*/':
                typ = (
                    TokenType.PLUS if self.current_char == '+' else
                    TokenType.MINUS if self.current_char == '-' else
                    TokenType.MULTIPLY if self.current_char == '*' else
                    TokenType.DIVIDE
                )
                tokens.append(Token(typ, self.current_char, self.position))
                self.advance()

            elif self.current_char in '=<>!':
                op = self.current_char
                self.advance()
                if self.current_char in ('=', '>'):
                    op += self.current_char
                    self.advance()

                # Fixed line – added final else
                typ = (
                    TokenType.EQUALS          if op == '=' else
                    TokenType.NOT_EQUALS      if op in ('!=', '<>') else
                    TokenType.LESS_THAN       if op == '<' else
                    TokenType.GREATER_THAN    if op == '>' else
                    TokenType.LESS_EQUAL      if op == '<=' else
                    TokenType.GREATER_EQUAL   if op == '>=' else
                    TokenType.NOT_EQUALS       # fallback for '!' alone
                )
                tokens.append(Token(typ, op, self.position - len(op) + 1))

            else:
                raise TokenizerException(f"Unexpected character '{self.current_char}' at position {self.position}")

        tokens.append(Token(TokenType.EOF, '', self.position))
        return tokens