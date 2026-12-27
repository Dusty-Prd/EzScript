from pathlib import Path
from core.lexer import lex


def format_source(source):
    """Normalize indentation to four spaces and trim trailing whitespace."""
    lines = lex(source)
    output = []
    current_indent = 0
    for item in lines:
        output.append((" " * item.indent) + item.content.rstrip())
    return "\n".join(output) + ("\n" if output else "")


def format_file(filename):
    path = Path(filename)
    original = path.read_text(encoding="utf-8")
    formatted = format_source(original)
    path.write_text(formatted, encoding="utf-8")
    return path
