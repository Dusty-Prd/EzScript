import re
from .lexer import lex
from .ast_nodes import (
    Program, Text, SetVariable, Ask, ExpressionStatement, If, Repeat,
    While, Function, Return, Import, Pass
)
from .errors import EzSyntaxError


class Parser:
    def parse(self, source):
        self.lines = lex(source)
        self.index = 0
        statements = self._block(0)
        if self.index < len(self.lines):
            line = self.lines[self.index]
            raise EzSyntaxError(f"Line {line.number}: unexpected indentation")
        return Program(statements)

    def _block(self, indent):
        statements = []
        while self.index < len(self.lines):
            item = self.lines[self.index]
            if item.indent < indent:
                break
            if item.indent > indent:
                raise EzSyntaxError(f"Line {item.number}: unexpected indentation")
            content, number = item.content, item.number
            self.index += 1

            if content == "else:":
                self.index -= 1
                break

            if content.startswith("if ") and content.endswith(":"):
                condition = content[3:-1].strip()
                body = self._required_child(indent, number)
                otherwise = []
                if self.index < len(self.lines):
                    nxt = self.lines[self.index]
                    if nxt.indent == indent and nxt.content == "else:":
                        self.index += 1
                        otherwise = self._required_child(indent, nxt.number)
                statements.append(If(condition, body, otherwise, number))
                continue

            repeat = re.fullmatch(r"repeat\s+(.+?)\s+times:", content)
            if repeat:
                body = self._required_child(indent, number)
                statements.append(Repeat(repeat.group(1), body, number))
                continue

            if content.startswith("while ") and content.endswith(":"):
                body = self._required_child(indent, number)
                statements.append(While(content[6:-1].strip(), body, number))
                continue

            function = re.fullmatch(r"(?:function|func)\s+([A-Za-z_]\w*)\s*\((.*?)\):", content)
            if function:
                params = [p.strip() for p in function.group(2).split(",") if p.strip()]
                if any(not re.fullmatch(r"[A-Za-z_]\w*", p) for p in params):
                    raise EzSyntaxError(f"Line {number}: invalid function parameter")
                if len(params) != len(set(params)):
                    raise EzSyntaxError(f"Line {number}: duplicate function parameter")
                body = self._required_child(indent, number)
                statements.append(Function(function.group(1), params, body, number))
                continue

            if content.startswith("text ") or content.startswith("print "):
                expression = content.split(" ", 1)[1].strip()
                if not expression:
                    raise EzSyntaxError(f"Line {number}: text needs a value")
                statements.append(Text(expression, number))
                continue

            set_match = re.fullmatch(r"set\s+([A-Za-z_]\w*)\s+to\s+(.+)", content)
            if set_match:
                statements.append(SetVariable(set_match.group(1), set_match.group(2), number))
                continue

            ask_match = re.fullmatch(
                r'ask\s+(.+?)\s+and\s+save\s+as\s+([A-Za-z_]\w*)', content
            )
            if ask_match:
                statements.append(Ask(ask_match.group(1), ask_match.group(2), number))
                continue

            ret = re.fullmatch(r"return(?:\s+(.+))?", content)
            if ret:
                statements.append(Return(ret.group(1) or "none", number))
                continue

            imp = re.fullmatch(r"import\s+([A-Za-z_]\w*)", content)
            if imp:
                statements.append(Import(imp.group(1), number))
                continue

            if content == "pass":
                statements.append(Pass(number))
                continue

            if content.endswith(":"):
                raise EzSyntaxError(f"Line {number}: unknown block statement '{content}'")

            statements.append(ExpressionStatement(content, number))
        return statements

    def _required_child(self, parent_indent, line_number):
        if self.index >= len(self.lines) or self.lines[self.index].indent <= parent_indent:
            raise EzSyntaxError(f"Line {line_number}: expected an indented block")
        child_indent = self.lines[self.index].indent
        if child_indent != parent_indent + 4:
            raise EzSyntaxError(f"Line {self.lines[self.index].number}: block must be indented by 4 spaces")
        return self._block(child_indent)
