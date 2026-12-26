from .errors import InvalidSyntaxError, UnclosedBlockError
from .lexer import (
    TT_ARROW,
    TT_COMMA,
    TT_DIV,
    TT_EE,
    TT_EOF,
    TT_EQ,
    TT_FLOAT,
    TT_GT,
    TT_GTE,
    TT_IDENTIFIER,
    TT_INT,
    TT_KEYWORD,
    TT_LPAREN,
    TT_LSQUARE,
    TT_LT,
    TT_LTE,
    TT_MINUS,
    TT_MOD,
    TT_MUL,
    TT_NE,
    TT_NEWLINE,
    TT_PLUS,
    TT_POW,
    TT_RPAREN,
    TT_RSQUARE,
    TT_STRING,
)
from .nodes import (
    AssertNode,
    BinOpNode,
    BreakNode,
    CallNode,
    ConstantNode,
    ContinueNode,
    ForEachNode,
    ForNode,
    FuncDefNode,
    IfNode,
    ImportNode,
    IndexNode,
    ListNode,
    NumberNode,
    ReassignNode,
    ReturnNode,
    StringNode,
    TestNode,
    UnaryOpNode,
    VarAccessNode,
    VarAssignNode,
    WhileNode,
)
from .words import TEST


BLOCK_ENDS = ("КІНЕЦЬ", "А_ЯКЩО", "ІНАКШЕ")
STRAY = {
    "КІНЕЦЬ": "'КІНЕЦЬ' без відкритого блоку",
    "А_ЯКЩО": "'А_ЯКЩО' без відповідного 'ЯКЩО'",
    "ІНАКШЕ": "'ІНАКШЕ' без відповідного 'ЯКЩО'",
}


class _Failure(Exception):
    def __init__(self, error):
        self.error = error


def _describe(tok):
    if tok.type == TT_EOF:
        return "кінець програми"
    if tok.type == TT_NEWLINE and tok.value == "\n":
        return "кінець рядка"
    return f"'{tok.pos_start.ftxt[tok.pos_start.idx : tok.pos_end.idx]}'"


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.idx = 0
        self.depth = 0
        self.in_loop = False
        self.in_function = False
        self.test_names = set()

    @property
    def tok(self):
        return self.tokens[self.idx]

    def advance(self):
        tok = self.tok
        tok.depth = self.depth
        if tok.type != TT_EOF:
            self.idx += 1
        return tok

    def at(self, *keywords):
        return self.tok.type == TT_KEYWORD and self.tok.value in keywords

    def fail(self, details, tok=None):
        tok = tok or self.tok
        raise _Failure(InvalidSyntaxError(tok.pos_start, tok.pos_end, details))

    def unexpected(self, expected):
        self.fail(f"Очікується {expected}, а не {_describe(self.tok)}")

    def expect(self, type_, expected):
        if self.tok.type != type_:
            self.unexpected(expected)
        return self.advance()

    def expect_keyword(self, keyword):
        if not self.at(keyword):
            self.unexpected(f"'{keyword}'")
        return self.advance()

    def name(self):
        return self.expect(TT_IDENTIFIER, "ім'я")

    def skip_newlines(self):
        while self.tok.type == TT_NEWLINE:
            self.advance()

    def opens_block(self):
        return self.tok.type in (TT_NEWLINE, TT_EOF)

    def close(self, opener):
        if self.tok.type == TT_EOF:
            details = f"Блок '{opener.value}' не закрито: очікується 'КІНЕЦЬ'"
            raise _Failure(
                UnclosedBlockError(opener.pos_start, opener.pos_end, details)
            )
        self.expect_keyword("КІНЕЦЬ")

    def parse(self):
        try:
            program = self.statements(top=True)
            if self.tok.type != TT_EOF:
                self.fail(STRAY[self.tok.value])
        except _Failure as failure:
            return None, failure.error
        except RecursionError:
            tok = self.tok
            return None, InvalidSyntaxError(
                tok.pos_start, tok.pos_end, "Надто глибока вкладеність"
            )
        return program, None

    def statements(self, top=False):
        pos_start = self.tok.pos_start.copy()
        statements = []
        self.depth += not top
        self.skip_newlines()

        while self.tok.type != TT_EOF and not self.at(*BLOCK_ENDS):
            statements.append(self.statement(top))
            if not self.opens_block() and not self.at(*BLOCK_ENDS):
                self.unexpected("новий рядок або ';'")
            self.skip_newlines()

        self.depth -= not top
        return ListNode(statements, pos_start, self.tok.pos_end.copy())

    def statement(self, top=False):
        pos_start = self.tok.pos_start.copy()

        if self.at("ПІДКЛЮЧИ"):
            if not top:
                self.fail("'ПІДКЛЮЧИ' можна писати лише на верхньому рівні")
            self.advance()
            path = self.expect(TT_STRING, "шлях у лапках")
            return ImportNode(path, pos_start)

        if self.at(TEST):
            if not top:
                self.fail("Тест можна оголосити лише на верхньому рівні файлу")
            return self.test_statement()

        if self.at("ПЕРЕКОНАЙСЯ"):
            self.advance()
            condition = self.expr()
            message = None
            if self.tok.type == TT_COMMA:
                self.advance()
                message = self.expr()
            return AssertNode(condition, message, pos_start)

        if self.at("ПОВЕРНИ"):
            if not self.in_function:
                self.fail("'ПОВЕРНИ' можна писати лише у функції")
            self.advance()
            expr = None
            if not self.opens_block() and not self.at(*BLOCK_ENDS):
                expr = self.expr()
            return ReturnNode(expr, pos_start, self.tok.pos_start.copy())

        if self.at("ДАЛІ", "ПЕРЕРВИ") and not self.in_loop:
            self.fail(f"'{self.tok.value}' можна писати лише в циклі")

        if self.at("ДАЛІ"):
            self.advance()
            return ContinueNode(pos_start, self.tok.pos_start.copy())

        if self.at("ПЕРЕРВИ"):
            self.advance()
            return BreakNode(pos_start, self.tok.pos_start.copy())

        if self.at("ЯКЩО"):
            return self.if_statement()
        if self.at("ДЛЯ"):
            return self.for_statement()
        if self.at("ПОКИ"):
            return self.while_statement()
        if self.at("ЗМІННА"):
            self.advance()
            var_name = self.name()
            self.expect(TT_EQ, "'='")
            return VarAssignNode(var_name, self.expr())
        # A name is never the last token: at least the end of the program follows.
        if self.tok.type == TT_IDENTIFIER and self.tokens[self.idx + 1].type == TT_EQ:
            var_name = self.advance()
            self.advance()
            return ReassignNode(var_name, self.expr())

        return self.expr()

    def expr(self):
        return self.bin_op(self.and_expr, ((TT_KEYWORD, "АБО"),))

    def and_expr(self):
        return self.bin_op(self.not_expr, ((TT_KEYWORD, "ТА"),))

    def not_expr(self):
        if self.at("НЕ"):
            op_tok = self.advance()
            return UnaryOpNode(op_tok, self.not_expr())

        return self.comp_expr()

    def comp_expr(self):
        return self.bin_op(
            self.arith_expr, (TT_EE, TT_NE, TT_LT, TT_GT, TT_LTE, TT_GTE)
        )

    def arith_expr(self):
        return self.bin_op(self.term, (TT_PLUS, TT_MINUS))

    def term(self):
        return self.bin_op(self.factor, (TT_MUL, TT_DIV, TT_MOD))

    def factor(self):
        if self.tok.type in (TT_PLUS, TT_MINUS):
            op_tok = self.advance()
            return UnaryOpNode(op_tok, self.factor())

        return self.power()

    def power(self):
        return self.bin_op(self.call, (TT_POW,), self.factor)

    def call(self):
        node = self.atom()

        while self.tok.type in (TT_LPAREN, TT_LSQUARE):
            if self.advance().type == TT_LPAREN:
                arg_nodes, _ = self.comma_separated(self.expr, TT_RPAREN, ")")
                node = CallNode(node, arg_nodes)
            else:
                index = self.expr()
                end = self.expect(TT_RSQUARE, "']'")
                node = IndexNode(node, index, end.pos_end)

        return node

    def comma_separated(self, item, closing_type, closing):
        items = []
        if self.tok.type != closing_type:
            items.append(item())
            while self.tok.type == TT_COMMA:
                self.advance()
                items.append(item())
        return items, self.expect(closing_type, f"',' або '{closing}'")

    def atom(self):
        tok = self.tok

        if tok.type in (TT_INT, TT_FLOAT):
            return NumberNode(self.advance())
        if tok.type == TT_STRING:
            return StringNode(self.advance())
        if self.at("ПРАВДА", "НЕПРАВДА", "НІЧОГО"):
            return ConstantNode(self.advance())
        if tok.type == TT_IDENTIFIER:
            return VarAccessNode(self.advance())
        if tok.type == TT_LPAREN:
            self.advance()
            expr = self.expr()
            self.expect(TT_RPAREN, "')'")
            return expr
        if tok.type == TT_LSQUARE:
            return self.list_expr()
        if self.at("ЗМІННА", "ЯКЩО", "ДЛЯ", "ПОКИ", "ПЕРЕКОНАЙСЯ"):
            self.fail(f"'{tok.value}' є оператором і не має значення")
        if self.at("ФУНКЦІЯ"):
            return self.func_def()

        self.unexpected("вираз")

    def list_expr(self):
        pos_start = self.advance().pos_start.copy()
        elements, end = self.comma_separated(self.expr, TT_RSQUARE, "]")
        return ListNode(elements, pos_start, end.pos_end.copy())

    def if_statement(self):
        opener = self.advance()
        cases = []
        block = False

        while True:
            condition = self.expr()
            self.expect_keyword("ТОДІ")
            if self.opens_block():
                block = True
                cases.append((condition, self.statements()))
            else:
                cases.append((condition, self.statement()))
                if block:
                    self.skip_newlines()
            if not self.at("А_ЯКЩО"):
                break
            self.advance()

        else_body = None
        if self.at("ІНАКШЕ"):
            self.advance()
            if not self.opens_block():
                # An inline ІНАКШЕ ends the whole ЯКЩО, so no КІНЕЦЬ follows.
                return IfNode(cases, self.statement())
            block = True
            else_body = self.statements()

        if block:
            self.close(opener)
        return IfNode(cases, else_body)

    def test_statement(self):
        opener = self.advance()
        name = self.expect(TT_STRING, "назва тесту в лапках")
        if name.value in self.test_names:
            self.fail(f'Тест із назвою "{name.value}" уже є в цьому файлі', name)
        self.test_names.add(name.value)
        self.expect_keyword("ТОДІ")
        if self.opens_block():
            body = self.statements()
            self.close(opener)
        else:
            body = self.statement()
        return TestNode(name.value, body, self.span(opener))

    def loop_body(self, opener):
        self.expect_keyword("ТОДІ")
        outer, self.in_loop = self.in_loop, True
        if self.opens_block():
            body = self.statements()
            self.close(opener)
        else:
            body = self.statement()
        self.in_loop = outer
        return body

    def for_statement(self):
        opener = self.advance()
        var_name = self.name()
        if self.at("СЕРЕД"):
            self.advance()
            iterable = self.expr()
            return ForEachNode(var_name, iterable, self.loop_body(opener))
        self.expect(TT_EQ, "'=' або 'СЕРЕД'")
        start_value = self.expr()
        self.expect_keyword("ДО")
        end_value = self.expr()
        step_value = None
        if self.at("КРОК"):
            self.advance()
            step_value = self.expr()

        body = self.loop_body(opener)
        return ForNode(var_name, start_value, end_value, step_value, body)

    def while_statement(self):
        opener = self.advance()
        condition = self.expr()
        return WhileNode(condition, self.loop_body(opener))

    def func_def(self):
        opener = self.advance()
        var_name_tok = self.advance() if self.tok.type == TT_IDENTIFIER else None
        self.expect(TT_LPAREN, "'('" if var_name_tok else "ім'я функції або '('")
        arg_name_toks, _ = self.comma_separated(self.name, TT_RPAREN, ")")

        if self.tok.type == TT_ARROW:
            self.advance()
            body = self.expr()
            span = self.span(opener)
            return FuncDefNode(var_name_tok, arg_name_toks, body, True, span)

        if not self.opens_block():
            self.unexpected("'->' або новий рядок")
        outer = self.in_loop, self.in_function
        self.in_loop, self.in_function = False, True
        body = self.statements()
        self.close(opener)
        self.in_loop, self.in_function = outer
        span = self.span(opener)
        return FuncDefNode(var_name_tok, arg_name_toks, body, False, span)

    def span(self, opener):
        """The first and the last token of what the opening word starts."""
        return opener, self.tokens[self.idx - 1]

    def bin_op(self, func_a, ops, func_b=None):
        left = func_a()

        while self.tok.type in ops or (self.tok.type, self.tok.value) in ops:
            op_tok = self.advance()
            left = BinOpNode(left, op_tok, (func_b or func_a)())

        return left
