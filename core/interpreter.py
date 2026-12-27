from pathlib import Path
from .parser import Parser
from .runtime import Runtime
from .errors import EzScriptError, ReturnSignal


class Interpreter:
    def __init__(self, input_fn=input, output_fn=print, project_root=None):
        self.parser = Parser()
        self.runtime = Runtime(input_fn, output_fn, project_root)

    def run(self, source):
        try:
            program = self.parser.parse(source)
            self.runtime.execute_block(program.statements)
            return True
        except ReturnSignal:
            self.runtime.output("EzScript Error: return can only be used inside a function")
            return False
        except EzScriptError as exc:
            line = getattr(exc, "ez_line", None)
            prefix = f"Line {line}: " if line else ""
            self.runtime.output(f"EzScript Error: {prefix}{exc}")
            return False

    def run_file(self, filename):
        path = Path(filename).resolve()
        try:
            source = path.read_text(encoding="utf-8")
        except OSError as exc:
            self.runtime.output(f"EzScript Error: Cannot open '{filename}': {exc}")
            return False

        project_root = path.parent
        for candidate in (path.parent, *path.parents):
            if (candidate / "libraries").is_dir():
                project_root = candidate
                break
        self.runtime.project_root = project_root
        return self.run(source)

    def check(self, source):
        self.parser.parse(source)
        return True
