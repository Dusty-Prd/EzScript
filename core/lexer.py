"""Small source-line lexer used for indentation and comment handling."""

from dataclasses import dataclass
from .errors import EzSyntaxError


@dataclass
class SourceLine:
    number: int
    indent: int
    content: str


def lex(source):
    result = []
    for number, raw in enumerate(source.splitlines(), 1):
        if "\t" in raw[:len(raw) - len(raw.lstrip())]:
            raise EzSyntaxError(f"Line {number}: use spaces, not tabs, for indentation")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        if indent % 4:
            raise EzSyntaxError(f"Line {number}: indentation must use multiples of 4 spaces")
        result.append(SourceLine(number, indent, stripped))
    return result
