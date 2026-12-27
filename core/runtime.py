import ast
import operator
import math
import json
from pathlib import Path

from .environment import Environment
from .errors import (
    EzRuntimeError, EzNameError, EzTypeError, EzSyntaxError, ReturnSignal
)
from .ast_nodes import (
    Text, SetVariable, Ask, ExpressionStatement, If, Repeat, While,
    Function, Return, Import, Pass
)


class UserFunction:
    def __init__(self, node, closure):
        self.node = node
        self.closure = closure


class Runtime:
    MAX_LOOP = 100000
    MAX_CALL_DEPTH = 100

    def __init__(self, input_fn=input, output_fn=print, project_root=None):
        self.input = input_fn
        self.output = output_fn
        self.project_root = Path(project_root or Path.cwd()).resolve()
        self.environment = Environment()
        self.call_depth = 0
        self._install_builtins()

    def _install_builtins(self):
        builtins = {
            "length": len,
            "upper": lambda value: str(value).upper(),
            "lower": lambda value: str(value).lower(),
            "str": str,
            "number": self._number,
            "integer": int,
            "round": round,
            "abs": abs,
            "min": min,
            "max": max,
            "sum": sum,
            "range": lambda *args: list(range(*[int(x) for x in args])),
            "sqrt": math.sqrt,
            "floor": math.floor,
            "ceil": math.ceil,
            "contains": lambda collection, value: value in collection,
            "append": self._append,
            "remove": self._remove,
            "read_file": self._read_file,
            "write_file": self._write_file,
            "exists": lambda path: self._safe_path(path).exists(),
            "json_parse": json.loads,
            "json_stringify": lambda value: json.dumps(value, ensure_ascii=False),
        }
        for name, value in builtins.items():
            self.environment.define(name, value)
        self.environment.define("true", True)
        self.environment.define("false", False)
        self.environment.define("none", None)

    @staticmethod
    def _number(value):
        try:
            number = float(value)
            return int(number) if number.is_integer() else number
        except (ValueError, TypeError):
            raise EzTypeError(f"Cannot convert {value!r} to a number")

    @staticmethod
    def _append(collection, value):
        if not isinstance(collection, list):
            raise EzTypeError("append() expects a list")
        collection.append(value)
        return collection

    @staticmethod
    def _remove(collection, value):
        if not isinstance(collection, list):
            raise EzTypeError("remove() expects a list")
        collection.remove(value)
        return collection

    def _safe_path(self, filename):
        path = (self.project_root / str(filename)).resolve()
        if path != self.project_root and self.project_root not in path.parents:
            raise EzRuntimeError("File access outside the project folder is not allowed")
        return path

    def _read_file(self, filename):
        path = self._safe_path(filename)
        try:
            return path.read_text(encoding="utf-8")
        except OSError as exc:
            raise EzRuntimeError(f"Cannot read file '{filename}': {exc}")

    def _write_file(self, filename, content):
        path = self._safe_path(filename)
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(str(content), encoding="utf-8")
            return True
        except OSError as exc:
            raise EzRuntimeError(f"Cannot write file '{filename}': {exc}")

    def evaluate(self, expression, env=None):
        env = env or self.environment
        expression = self._normalize_expression(expression)
        try:
            tree = ast.parse(expression, mode="eval")
        except SyntaxError as exc:
            raise EzSyntaxError(f"Invalid expression: {exc.msg}")
        return self._eval_node(tree.body, env)

    @staticmethod
    def _normalize_expression(expression):
        expression = expression.strip()
        replacements = {
            " is greater than ": " > ",
            " is less than ": " < ",
            " is not ": " != ",
            " is equal to ": " == ",
            " is ": " == ",
        }
        for old, new in replacements.items():
            expression = expression.replace(old, new)
        return expression

    def _eval_node(self, node, env):
        binary = {
            ast.Add: operator.add, ast.Sub: operator.sub,
            ast.Mult: operator.mul, ast.Div: operator.truediv,
            ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
            ast.Pow: operator.pow,
        }
        unary = {ast.UAdd: operator.pos, ast.USub: operator.neg, ast.Not: operator.not_}
        compare = {
            ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
            ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
            ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b,
        }
        try:
            if isinstance(node, ast.Constant):
                return node.value
            if isinstance(node, ast.Name):
                return env.get(node.id)
            if isinstance(node, ast.List):
                return [self._eval_node(x, env) for x in node.elts]
            if isinstance(node, ast.Tuple):
                return tuple(self._eval_node(x, env) for x in node.elts)
            if isinstance(node, ast.Dict):
                return {
                    self._eval_node(k, env): self._eval_node(v, env)
                    for k, v in zip(node.keys, node.values)
                }
            if isinstance(node, ast.BinOp) and type(node.op) in binary:
                return binary[type(node.op)](
                    self._eval_node(node.left, env), self._eval_node(node.right, env)
                )
            if isinstance(node, ast.UnaryOp) and type(node.op) in unary:
                return unary[type(node.op)](self._eval_node(node.operand, env))
            if isinstance(node, ast.BoolOp):
                if isinstance(node.op, ast.And):
                    result = True
                    for value in node.values:
                        result = self._eval_node(value, env)
                        if not result:
                            return result
                    return result
                result = False
                for value in node.values:
                    result = self._eval_node(value, env)
                    if result:
                        return result
                return result
            if isinstance(node, ast.Compare):
                left = self._eval_node(node.left, env)
                for op, comparator in zip(node.ops, node.comparators):
                    right = self._eval_node(comparator, env)
                    if type(op) not in compare or not compare[type(op)](left, right):
                        return False
                    left = right
                return True
            if isinstance(node, ast.Subscript):
                return self._eval_node(node.value, env)[self._eval_node(node.slice, env)]
            if isinstance(node, ast.Slice):
                return slice(
                    self._eval_node(node.lower, env) if node.lower else None,
                    self._eval_node(node.upper, env) if node.upper else None,
                    self._eval_node(node.step, env) if node.step else None,
                )
            if isinstance(node, ast.Call):
                if not isinstance(node.func, ast.Name):
                    raise EzRuntimeError("Only named functions can be called")
                function = env.get(node.func.id)
                args = [self._eval_node(arg, env) for arg in node.args]
                if isinstance(function, UserFunction):
                    return self._call_user_function(function, args)
                if not callable(function):
                    raise EzTypeError(f"'{node.func.id}' is not a function")
                return function(*args)
            raise EzRuntimeError(f"Expression type '{type(node).__name__}' is not allowed")
        except (EzRuntimeError, EzSyntaxError):
            raise
        except Exception as exc:
            raise EzRuntimeError(str(exc))

    def _call_user_function(self, function, args):
        node = function.node
        if len(args) != len(node.parameters):
            raise EzRuntimeError(
                f"Function '{node.name}' expects {len(node.parameters)} argument(s), got {len(args)}"
            )
        if self.call_depth >= self.MAX_CALL_DEPTH:
            raise EzRuntimeError("Maximum function call depth reached")
        local = Environment(function.closure)
        for name, value in zip(node.parameters, args):
            local.define(name, value)
        self.call_depth += 1
        try:
            self.execute_block(node.body, local)
        except ReturnSignal as signal:
            return signal.value
        finally:
            self.call_depth -= 1
        return None

    def execute_block(self, statements, env=None):
        env = env or self.environment
        for statement in statements:
            try:
                self.execute(statement, env)
            except (EzRuntimeError, EzSyntaxError) as exc:
                if not getattr(exc, "ez_line", None):
                    exc.ez_line = getattr(statement, "line", None)
                raise

    def execute(self, statement, env):
        if isinstance(statement, Text):
            self.output(self.evaluate(statement.expression, env))
        elif isinstance(statement, SetVariable):
            env.set(statement.name, self.evaluate(statement.expression, env))
        elif isinstance(statement, Ask):
            prompt = self.evaluate(statement.prompt, env)
            env.set(statement.name, self.input(str(prompt) + " "))
        elif isinstance(statement, ExpressionStatement):
            self.evaluate(statement.expression, env)
        elif isinstance(statement, If):
            branch = statement.body if self.evaluate(statement.condition, env) else statement.otherwise
            self.execute_block(branch, env)
        elif isinstance(statement, Repeat):
            count = self.evaluate(statement.count, env)
            if not isinstance(count, int) or count < 0:
                raise EzRuntimeError("repeat count must be a non-negative integer")
            if count > self.MAX_LOOP:
                raise EzRuntimeError(f"repeat limit is {self.MAX_LOOP}")
            for _ in range(count):
                self.execute_block(statement.body, env)
        elif isinstance(statement, While):
            iterations = 0
            while self.evaluate(statement.condition, env):
                iterations += 1
                if iterations > self.MAX_LOOP:
                    raise EzRuntimeError(f"while loop limit is {self.MAX_LOOP}")
                self.execute_block(statement.body, env)
        elif isinstance(statement, Function):
            env.define(statement.name, UserFunction(statement, env))
        elif isinstance(statement, Return):
            raise ReturnSignal(self.evaluate(statement.expression, env))
        elif isinstance(statement, Import):
            self.import_module(statement.module, env, statement.line)
        elif isinstance(statement, Pass):
            return
        else:
            raise EzRuntimeError(f"Unknown statement: {type(statement).__name__}")

    def import_module(self, module, env, line):
        path = self.project_root / "libraries" / f"{module}.ez"
        if not path.exists():
            raise EzRuntimeError(f"Module '{module}' not found in libraries/")
        from .parser import Parser
        program = Parser().parse(path.read_text(encoding="utf-8"))
        self.execute_block(program.statements, env)
