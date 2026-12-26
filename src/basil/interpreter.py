import operator
import os
import sys

from .builtin_functions import BuiltInFunction
from .errors import RTError
from .lexer import (
    TT_COMMENT,
    TT_DIV,
    TT_EE,
    TT_GT,
    TT_GTE,
    TT_KEYWORD,
    TT_LT,
    TT_LTE,
    TT_MINUS,
    TT_MOD,
    TT_MUL,
    TT_NE,
    TT_PLUS,
    TT_POW,
    Lexer,
)
from .nodes import BinOpNode
from .parser import Parser
from .values import (
    NOTHING,
    BaseFunction,
    Boolean,
    Context,
    List,
    Number,
    RTResult,
    String,
    SymbolTable,
)
from .words import FUNCTIONS, PI, TEST_SUFFIX

ORDERINGS = {
    TT_LT: operator.lt,
    TT_GT: operator.gt,
    TT_LTE: operator.le,
    TT_GTE: operator.ge,
}

# What Python may raise in the middle of a valid operation.
LIMITS = {
    OverflowError: "Число надто велике",
    MemoryError: "Недостатньо пам'яті",
    RecursionError: "Надто глибока рекурсія чи вкладеність",
}

# Nested calls of Basil functions; each takes a few dozen frames of Python.
MAX_DEPTH = 2000
sys.setrecursionlimit(100_000)

# Numbers are as long as the program makes them.
sys.set_int_max_str_digits(0)


class Function(BaseFunction):
    def __init__(self, name, body_node, arg_names, should_auto_return):
        super().__init__(name)
        self.body_node = body_node
        self.arg_names = arg_names
        self.should_auto_return = should_auto_return

    def execute(self, args, interpreter):
        res = RTResult()
        exec_ctx = self.generate_new_context()
        if exec_ctx.depth > MAX_DEPTH:
            return res.failure(
                RTError(
                    self.pos_start,
                    self.pos_end,
                    f"Надто глибока рекурсія: понад {MAX_DEPTH} вкладених викликів",
                    self.context,
                )
            )

        res.register(self.check_and_populate_args(self.arg_names, args, exec_ctx))
        if res.should_return():
            return res

        value = res.register(interpreter.visit(self.body_node, exec_ctx))
        if res.should_return() and res.func_return_value is None:
            return res

        ret_value = (
            (value if self.should_auto_return else None)
            or res.func_return_value
            or NOTHING
        )
        return res.success(ret_value)

    def __repr__(self):
        return f"<функція {self.name}>"


class Interpreter:
    def __init__(self):
        self.globals = SymbolTable(builtins)
        self.imported = set()
        self.testing = False

    def run_file(self, path):
        return self.run_source(path, read_source(path))

    def run_source(self, path, source):
        node, error = parse(path, source)
        if error:
            return error

        self.imported.add(_file_key(path))
        return self.run_node(node).error

    def run_node(self, node):
        return self.visit(node, self.program_context())

    def run_test(self, path, program, test):
        """Run the file and then one of its tests; return the error, if any."""
        self.testing = True
        self.imported.add(_file_key(path))
        context = self.program_context()
        result = self.visit(program, context)
        if not result.error:
            scope = Context(f'тест "{test.name}"', context, test.pos_start)
            scope.symbol_table = SymbolTable(self.globals)
            result = self.visit(test.body_node, scope)
        return result.error

    def program_context(self):
        context = Context("<програма>")
        context.symbol_table = self.globals
        return context

    def visit(self, node, context):
        method_name = f"visit_{type(node).__name__}"
        method = getattr(self, method_name, self.no_visit_method)
        try:
            return method(node, context)
        except tuple(LIMITS) as error:
            return RTResult().failure(
                RTError(node.pos_start, node.pos_end, LIMITS[type(error)], context)
            )

    def no_visit_method(self, node, context):
        raise Exception(f"Не визначено методу visit_{type(node).__name__}")

    def visit_NumberNode(self, node, context):
        return RTResult().success(
            Number(node.tok.value)
            .set_context(context)
            .set_pos(node.pos_start, node.pos_end)
        )

    def visit_StringNode(self, node, context):
        return RTResult().success(
            String(node.tok.value)
            .set_context(context)
            .set_pos(node.pos_start, node.pos_end)
        )

    def visit_ConstantNode(self, node, context):
        constants = {
            "ПРАВДА": Boolean(True),
            "НЕПРАВДА": Boolean(False),
            "НІЧОГО": NOTHING,
        }
        value = constants[node.tok.value].copy()
        return RTResult().success(
            value.set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_TestNode(self, node, context):
        # Only run_test runs the body.
        return RTResult().success(NOTHING)

    def visit_AssertNode(self, node, context):
        res = RTResult()
        condition_node = node.condition_node
        # A failed test tells both sides of ==, each evaluated once.
        compared = (
            self.testing
            and isinstance(condition_node, BinOpNode)
            and condition_node.op_tok.type == TT_EE
        )
        if compared:
            left = res.register(self.visit(condition_node.left_node, context))
            if res.should_return():
                return res
            right = res.register(self.visit(condition_node.right_node, context))
            if res.should_return():
                return res
            passed = left == right
        else:
            condition = res.register(self.visit(condition_node, context))
            if res.should_return():
                return res
            passed = condition.is_true()
        if passed:
            return res.success(NOTHING)

        details = "Перевірка не пройшла"
        if node.message_node:
            message = res.register(self.visit(node.message_node, context))
            if res.should_return():
                return res
            details += f": {message}"
        if compared:
            values = f"ліворуч {left!r}, праворуч {right!r}"
            details += f" ({values})" if node.message_node else f": {values}"

        return res.failure(
            RTError(
                node.condition_node.pos_start,
                node.condition_node.pos_end,
                details,
                context,
            )
        )

    def visit_ImportNode(self, node, context):
        res = RTResult()
        fn = node.path_tok.pos_start.fn
        path = os.path.join(os.path.dirname(fn), node.path_tok.value)
        if path.endswith(TEST_SUFFIX):
            return res.failure(
                RTError(
                    node.path_tok.pos_start,
                    node.path_tok.pos_end,
                    f"Тестовий файл не можна підключати: {path}",
                    context,
                )
            )

        try:
            key = _file_key(path)
            if key in self.imported:
                return res.success(NOTHING)
            source = read_source(path)
        except (OSError, ValueError) as error:
            reason = (
                "файл не в кодуванні UTF-8"
                if isinstance(error, UnicodeError)
                else "не вдалося відкрити файл"
            )
            return res.failure(
                RTError(
                    node.path_tok.pos_start,
                    node.path_tok.pos_end,
                    f"Не вдалося підключити {path}: {reason}",
                    context,
                )
            )

        program, error = parse(path, source)
        if error:
            return res.failure(error)

        # Marked before running, so that a cycle back to this file is skipped.
        self.imported.add(key)
        module = Context("<програма>", context, node.pos_start)
        module.symbol_table = self.globals
        res.register(self.visit(program, module))
        if res.error:
            return res
        return res.success(NOTHING)

    def visit_ListNode(self, node, context):
        res = RTResult()
        elements = []

        for element_node in node.element_nodes:
            elements.append(res.register(self.visit(element_node, context)))
            if res.should_return():
                return res

        return res.success(
            List(elements).set_context(context).set_pos(node.pos_start, node.pos_end)
        )

    def visit_VarAccessNode(self, node, context):
        res = RTResult()
        var_name = node.var_name_tok.value
        value = context.symbol_table.get(var_name)

        if not value:
            return res.failure(
                RTError(
                    node.pos_start,
                    node.pos_end,
                    f"'{var_name}' не було визначено",
                    context,
                )
            )

        value = value.copy().set_pos(node.pos_start, node.pos_end).set_context(context)
        return res.success(value)

    def visit_IndexNode(self, node, context):
        res = RTResult()
        target = res.register(self.visit(node.target_node, context))
        if res.should_return():
            return res

        index = res.register(self.visit(node.index_node, context))
        if res.should_return():
            return res

        items = _items(target)
        culprit = node.index_node
        if items is None:
            culprit = node.target_node
            details = "Індексувати можна лише список або рядок"
        elif not (isinstance(index, Number) and isinstance(index.value, int)):
            details = "Індекс має бути цілим числом"
        elif not -len(items) <= index.value < len(items):
            details = f"Індекс за межами: довжина дорівнює {len(items)}"
        else:
            value = _item(items[index.value])
            return res.success(
                value.set_context(context).set_pos(node.pos_start, node.pos_end)
            )

        return res.failure(
            RTError(culprit.pos_start, culprit.pos_end, details, context)
        )

    def visit_VarAssignNode(self, node, context):
        res = RTResult()
        var_name = node.var_name_tok.value
        value = res.register(self.visit(node.value_node, context))
        if res.should_return():
            return res

        context.symbol_table.set(var_name, value)
        return res.success(NOTHING)

    def visit_ReassignNode(self, node, context):
        res = RTResult()
        name_tok = node.var_name_tok
        value = res.register(self.visit(node.value_node, context))
        if res.should_return():
            return res

        if not context.symbol_table.assign(name_tok.value, value):
            return res.failure(
                RTError(
                    name_tok.pos_start,
                    name_tok.pos_end,
                    f"'{name_tok.value}' не оголошено: спершу напишіть "
                    f"'ЗМІННА {name_tok.value} = …'",
                    context,
                )
            )
        return res.success(NOTHING)

    def visit_BinOpNode(self, node, context):
        res = RTResult()
        left = res.register(self.visit(node.left_node, context))
        if res.should_return():
            return res

        if node.op_tok.type == TT_KEYWORD:
            # АБО is settled by a true left operand, ТА by a false one.
            if left.is_true() == (node.op_tok.value == "АБО"):
                return res.success(left)
            return self.visit(node.right_node, context)

        right = res.register(self.visit(node.right_node, context))
        if res.should_return():
            return res

        if node.op_tok.type == TT_PLUS:
            result, error = left.added_to(right)
        elif node.op_tok.type == TT_MINUS:
            result, error = left.subbed_by(right)
        elif node.op_tok.type == TT_MUL:
            result, error = left.multed_by(right)
        elif node.op_tok.type == TT_DIV:
            result, error = left.dived_by(right)
        elif node.op_tok.type == TT_MOD:
            result, error = left.modded_by(right)
        elif node.op_tok.type == TT_POW:
            result, error = left.powed_by(right)
        elif node.op_tok.type == TT_EE:
            result, error = Boolean(left == right), None
        elif node.op_tok.type == TT_NE:
            result, error = Boolean(left != right), None
        else:
            result, error = left.compare(ORDERINGS[node.op_tok.type], right)

        if error:
            return res.failure(error)
        else:
            result.set_context(context).set_pos(node.pos_start, node.pos_end)
            return res.success(result)

    def visit_UnaryOpNode(self, node, context):
        res = RTResult()
        value = res.register(self.visit(node.node, context))
        if res.should_return():
            return res

        if node.op_tok.type == TT_KEYWORD:
            result = Boolean(not value.is_true())
        elif isinstance(value, Number):
            sign = -1 if node.op_tok.type == TT_MINUS else 1
            result = Number(sign * value.value)
        else:
            return res.failure(
                RTError(node.pos_start, node.pos_end, "Невірний оператор", context)
            )

        result.set_context(context).set_pos(node.pos_start, node.pos_end)
        return res.success(result)

    def visit_IfNode(self, node, context):
        res = RTResult()

        for condition, body in node.cases:
            condition_value = res.register(self.visit(condition, context))
            if res.should_return():
                return res

            if condition_value.is_true():
                return self.run_body(body, context)

        if node.else_body:
            return self.run_body(node.else_body, context)

        return res.success(NOTHING)

    def run_body(self, body, context):
        res = RTResult()
        res.register(self.visit(body, context))
        if res.should_return():
            return res
        return res.success(NOTHING)

    def visit_ForNode(self, node, context):
        res = RTResult()

        bounds = []
        step_node = node.step_value_node
        for bound_node in (node.start_value_node, node.end_value_node, step_node):
            if not bound_node:
                bounds.append(1)
                continue
            bound = res.register(self.visit(bound_node, context))
            if res.should_return():
                return res

            details = None
            if not isinstance(bound, Number):
                details = "Межі та крок циклу мають бути числами"
            elif bound_node is step_node and bound.value == 0:
                details = "Крок циклу не може дорівнювати нулю"
            if details:
                return res.failure(
                    RTError(bound_node.pos_start, bound_node.pos_end, details, context)
                )
            bounds.append(bound.value)

        numbers = _count(*bounds)
        return self.for_each(node, numbers, context)

    def visit_ForEachNode(self, node, context):
        res = RTResult()
        iterable = res.register(self.visit(node.iterable_node, context))
        if res.should_return():
            return res

        items = _items(iterable)
        if items is None:
            return res.failure(
                RTError(
                    node.iterable_node.pos_start,
                    node.iterable_node.pos_end,
                    "Перебирати можна лише список або рядок",
                    context,
                )
            )
        return self.for_each(node, map(_item, items), context)

    def for_each(self, node, values, context):
        res = RTResult()

        for value in values:
            context.symbol_table.set(node.var_name_tok.value, value)
            res.register(self.visit(node.body_node, context))
            if res.loop_should_break:
                break
            if res.error or res.func_return_value:
                return res

        return res.success(NOTHING)

    def visit_WhileNode(self, node, context):
        res = RTResult()

        while True:
            condition = res.register(self.visit(node.condition_node, context))
            if res.should_return():
                return res

            if not condition.is_true():
                break

            res.register(self.visit(node.body_node, context))
            if (
                res.should_return()
                and not res.loop_should_continue
                and not res.loop_should_break
            ):
                return res

            if res.loop_should_break:
                break

        return res.success(NOTHING)

    def visit_FuncDefNode(self, node, context):
        res = RTResult()

        func_name = node.var_name_tok.value if node.var_name_tok else None
        body_node = node.body_node
        arg_names = [arg_name.value for arg_name in node.arg_name_toks]
        func_value = (
            Function(func_name, body_node, arg_names, node.should_auto_return)
            .set_context(context)
            .set_pos(node.pos_start, node.pos_end)
        )
        func_value.scope = context.symbol_table

        if node.var_name_tok:
            context.symbol_table.set(func_name, func_value)

        return res.success(func_value)

    def visit_CallNode(self, node, context):
        res = RTResult()
        args = []

        value_to_call = res.register(self.visit(node.node_to_call, context))
        if res.should_return():
            return res
        value_to_call = (
            value_to_call.copy()
            .set_pos(node.pos_start, node.pos_end)
            .set_context(context)
        )

        for arg_node in node.arg_nodes:
            args.append(res.register(self.visit(arg_node, context)))
            if res.should_return():
                return res

        return_value = res.register(value_to_call.execute(args, self))
        if res.should_return():
            return res
        return_value = (
            return_value.copy()
            .set_pos(node.pos_start, node.pos_end)
            .set_context(context)
        )
        return res.success(return_value)

    def visit_ReturnNode(self, node, context):
        res = RTResult()

        if node.node_to_return:
            value = res.register(self.visit(node.node_to_return, context))
            if res.should_return():
                return res
        else:
            value = NOTHING

        return res.success_return(value)

    def visit_ContinueNode(self, node, context):
        return RTResult().success_continue()

    def visit_BreakNode(self, node, context):
        return RTResult().success_break()


builtins = SymbolTable()
builtins.set(PI, Number.math_PI)
for name in FUNCTIONS:
    builtins.set(name, BuiltInFunction(name))


def _count(start, end, step):
    i = start
    while i < end if step > 0 else i > end:
        yield Number(i)
        i += step


def _items(value):
    if isinstance(value, List):
        return value.elements
    if isinstance(value, String):
        return value.value
    return None


def _item(item):
    # The characters of a string become strings only when they are read.
    return String(item) if isinstance(item, str) else item.copy()


def _file_key(path):
    return os.path.normcase(os.path.realpath(path))


def read_source(path):
    with open(path, encoding="utf-8-sig") as file:
        return file.read()


def parse(fn, text):
    tokens, error = Lexer(fn, text).make_tokens()
    if error:
        return None, error

    tokens = [token for token in tokens if token.type != TT_COMMENT]
    return Parser(tokens).parse()
