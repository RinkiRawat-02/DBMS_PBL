from backend.token_types import TokenType
from backend.ast.nodes import *
from backend.core.exceptions import ParserException

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self.current_token = self.tokens[0] if tokens else None

    def advance(self):
        self.position += 1
        self.current_token = self.tokens[self.position] if self.position < len(self.tokens) else None

    def expect(self, token_type):
        if self.current_token.type != token_type:
            raise ParserException(f"Expected {token_type.name}, got {self.current_token.type.name}")
        token = self.current_token
        self.advance()
        return token

    def match(self, *token_types):
        return self.current_token and self.current_token.type in token_types

    def parse(self):
        return self.parse_query()

    def parse_query(self):
        if self.match(TokenType.SELECT):
            return self.parse_select_statement()
        elif self.match(TokenType.INSERT):
            return self.parse_insert_statement()
        raise ParserException("Unsupported statement type")

    def parse_select_statement(self):
        node = SelectNode([], [])
        self.expect(TokenType.SELECT)
        if self.match(TokenType.DISTINCT):
            node.distinct = True
            self.advance()
        node.columns = self.parse_select_list()
        self.expect(TokenType.FROM)
        node.tables = self.parse_table_list()
        if self.match(TokenType.WHERE):
            self.advance()
            node.where = self.parse_condition()
        if self.match(TokenType.GROUP):
            self.advance()
            self.expect(TokenType.BY)
            group_cols = self.parse_column_list()
            node.groupby = GroupByNode(group_cols)
            if self.match(TokenType.HAVING):
                self.advance()
                node.groupby.having = self.parse_condition()
        if self.match(TokenType.ORDER):
            self.advance()
            self.expect(TokenType.BY)
            items = []
            while True:
                expr = self.parse_expression()
                direction = 'ASC'
                if self.match(TokenType.ASC, TokenType.DESC):
                    direction = self.current_token.value
                    self.advance()
                nulls = None
                if self.match(TokenType.NULLS):
                    self.advance()
                    if self.match(TokenType.FIRST, TokenType.LAST):
                        nulls = self.current_token.value
                        self.advance()
                items.append((expr, direction, nulls))
                if not self.match(TokenType.COMMA):
                    break
                self.advance()
            node.orderby = OrderByNode(items)
        while self.match(TokenType.UNION, TokenType.INTERSECT, TokenType.EXCEPT):
            op = self.current_token.value
            self.advance()
            all_flag = self.match(TokenType.ALL)
            if all_flag:
                self.advance()
            right = self.parse_select_statement()
            node = SetOperationNode(op, node, right, all_flag)
        return node

    def parse_select_list(self):
        columns = []
        while True:
            if self.match(TokenType.STAR):
                columns.append(ColumnNode('*'))
                self.advance()
            else:
                col = self.parse_column()
                if self.match(TokenType.AS):
                    self.advance()
                    col.alias = self.expect(TokenType.IDENTIFIER).value
                # Aggregate
                if col.name.upper() in ['COUNT', 'SUM', 'AVG', 'MIN', 'MAX']:
                    func = col.name.upper()
                    col = self.parse_aggregate(func)
                columns.append(col)
            if not self.match(TokenType.COMMA):
                break
            self.advance()
        return columns

    def parse_column(self):
        table = None
        if self.match(TokenType.IDENTIFIER):
            table = self.current_token.value
            self.advance()
            if self.match(TokenType.DOT):
                self.advance()
                name = self.current_token.value
                self.advance()
                return ColumnNode(name, table)
        name = self.current_token.value
        self.advance()
        return ColumnNode(name, table)

    def parse_aggregate(self, func):
        self.expect(TokenType.LPAREN)
        expr = self.parse_expression()
        self.expect(TokenType.RPAREN)
        return AggregateNode(func, expr)

    def parse_table_list(self):
        tables = []
        name = self.current_token.value
        self.advance()
        alias = None
        if self.match(TokenType.AS):
            self.advance()
            alias = self.current_token.value
            self.advance()
        tables.append(TableNode(name, alias))
        return tables

    def parse_condition(self):
        left = self.parse_expression()
        op = self.current_token.value
        self.advance()
        right = self.parse_expression()
        return ComparisonNode(left, op, right)

    def parse_expression(self):
        if self.match(TokenType.IDENTIFIER):
            name = self.current_token.value
            self.advance()
            table = None
            if self.match(TokenType.DOT):
                table = name
                self.advance()
                name = self.current_token.value
                self.advance()
            return IdentifierNode(name, table)
        elif self.match(TokenType.NUMBER):
            val = self.current_token.value
            self.advance()
            return LiteralNode(val, 'NUMBER')
        raise ParserException("Invalid expression")

    def parse_column_list(self):
        return self.parse_select_list()

    def parse_insert_statement(self):
        self.advance()
        self.expect(TokenType.INTO)
        table_name = self.current_token.value
        self.advance()
        self.expect(TokenType.VALUES)
        return InsertNode(TableNode(table_name), [], [])