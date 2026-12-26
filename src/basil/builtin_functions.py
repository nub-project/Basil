import random

from .errors import EndOfInputError, RTError
from .values import (
    NOTHING,
    BaseFunction,
    Boolean,
    List,
    Number,
    RTResult,
    String,
)
from .words import FUNCTIONS


class BuiltInFunction(BaseFunction):
    def execute(self, args, interpreter):
        res = RTResult()
        exec_ctx = self.generate_new_context()

        method = getattr(self, f"execute_{FUNCTIONS[self.name]}")

        res.register(self.check_and_populate_args(method.arg_names, args, exec_ctx))
        if res.should_return():
            return res

        return_value = res.register(method(exec_ctx))
        if res.should_return():
            return res
        return res.success(return_value)

    def __repr__(self):
        return f"<вбудована функція {self.name}>"

    def execute_print(self, exec_ctx):
        print(str(exec_ctx.symbol_table.get("value")))
        return RTResult().success(NOTHING)

    execute_print.arg_names = ["value"]

    def execute_str(self, exec_ctx):
        return RTResult().success(String(str(exec_ctx.symbol_table.get("value"))))

    execute_str.arg_names = ["value"]

    def execute_input(self, exec_ctx):
        try:
            text = input()
        except EOFError:
            return RTResult().failure(
                EndOfInputError(
                    self.pos_start,
                    self.pos_end,
                    "Введення закінчилося, читати більше нічого",
                    exec_ctx,
                )
            )
        return RTResult().success(String(text))

    execute_input.arg_names = []

    def execute_is_number(self, exec_ctx):
        value = exec_ctx.symbol_table.get("value")
        return RTResult().success(Boolean(isinstance(value, Number)))

    execute_is_number.arg_names = ["value"]

    def execute_is_string(self, exec_ctx):
        value = exec_ctx.symbol_table.get("value")
        return RTResult().success(Boolean(isinstance(value, String)))

    execute_is_string.arg_names = ["value"]

    def execute_is_list(self, exec_ctx):
        value = exec_ctx.symbol_table.get("value")
        return RTResult().success(Boolean(isinstance(value, List)))

    execute_is_list.arg_names = ["value"]

    def execute_is_function(self, exec_ctx):
        value = exec_ctx.symbol_table.get("value")
        return RTResult().success(Boolean(isinstance(value, BaseFunction)))

    execute_is_function.arg_names = ["value"]

    def execute_append(self, exec_ctx):
        list_ = exec_ctx.symbol_table.get("list")
        value = exec_ctx.symbol_table.get("value")

        if not isinstance(list_, List):
            return RTResult().failure(
                RTError(
                    self.pos_start,
                    self.pos_end,
                    "Перший аргумент має бути списком",
                    exec_ctx,
                )
            )

        list_.elements.append(value)
        return RTResult().success(NOTHING)

    execute_append.arg_names = ["list", "value"]

    def execute_pop(self, exec_ctx):
        list_ = exec_ctx.symbol_table.get("list")
        index = exec_ctx.symbol_table.get("index")

        if not isinstance(list_, List):
            return RTResult().failure(
                RTError(
                    self.pos_start,
                    self.pos_end,
                    "Перший аргумент має бути списком",
                    exec_ctx,
                )
            )

        if not isinstance(index, Number):
            return RTResult().failure(
                RTError(
                    self.pos_start,
                    self.pos_end,
                    "Другий аргумент має бути числом",
                    exec_ctx,
                )
            )

        if not isinstance(index.value, int):
            return self.fail("Індекс має бути цілим числом", exec_ctx)

        try:
            element = list_.elements.pop(index.value)
        except (IndexError, OverflowError):
            return RTResult().failure(
                RTError(
                    self.pos_start,
                    self.pos_end,
                    "Елемент за цим індексом не може бути видалений зі списку, "
                    "оскільки індекс виходить за межі",
                    exec_ctx,
                )
            )
        return RTResult().success(element)

    execute_pop.arg_names = ["list", "index"]

    def execute_extend(self, exec_ctx):
        list_a = exec_ctx.symbol_table.get("list_a")
        list_b = exec_ctx.symbol_table.get("list_b")

        if not isinstance(list_a, List):
            return RTResult().failure(
                RTError(
                    self.pos_start,
                    self.pos_end,
                    "Перший аргумент має бути списком",
                    exec_ctx,
                )
            )

        if not isinstance(list_b, List):
            return RTResult().failure(
                RTError(
                    self.pos_start,
                    self.pos_end,
                    "Другий аргумент має бути списком",
                    exec_ctx,
                )
            )

        list_a.elements.extend(list_b.elements)
        return RTResult().success(NOTHING)

    execute_extend.arg_names = ["list_a", "list_b"]

    def execute_len(self, exec_ctx):
        value = exec_ctx.symbol_table.get("value")

        if isinstance(value, String):
            return RTResult().success(Number(len(value.value)))
        if isinstance(value, List):
            return RTResult().success(Number(len(value.elements)))
        return self.fail("Аргумент має бути списком або рядком", exec_ctx)

    execute_len.arg_names = ["value"]

    def execute_int(self, exec_ctx):
        return self.to_number(int, exec_ctx)

    execute_int.arg_names = ["value"]

    def execute_float(self, exec_ctx):
        return self.to_number(float, exec_ctx)

    execute_float.arg_names = ["value"]

    def to_number(self, convert, exec_ctx):
        value = exec_ctx.symbol_table.get("value")

        if isinstance(value, (Number, String)):
            try:
                return RTResult().success(Number(convert(value.value)))
            except (ValueError, OverflowError):
                pass
        return self.fail(f"{value!r} не є числом", exec_ctx)

    def execute_random(self, exec_ctx):
        low = exec_ctx.symbol_table.get("low")
        high = exec_ctx.symbol_table.get("high")

        if not all(
            isinstance(bound, Number) and isinstance(bound.value, int)
            for bound in (low, high)
        ):
            return self.fail("Межі мають бути цілими числами", exec_ctx)
        if low.value > high.value:
            return self.fail("Нижня межа більша за верхню", exec_ctx)

        return RTResult().success(Number(random.randint(low.value, high.value)))

    execute_random.arg_names = ["low", "high"]

    def fail(self, details, exec_ctx):
        return RTResult().failure(
            RTError(self.pos_start, self.pos_end, details, exec_ctx)
        )
