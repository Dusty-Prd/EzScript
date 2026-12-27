# EzScript

**Code without complexity.**

EzScript is a small, beginner-friendly interpreted programming language with readable, English-like syntax. Source files use the `.ez` extension.

> EzScript 1.0.0 is the first complete foundation release. It is a general-purpose scripting language foundation, not yet a replacement for Python, JavaScript, or a full web framework.

## Requirements

- Python 3.10 or newer
- Windows, macOS, or Linux
- No third-party runtime dependencies

## Run

```powershell
python main.py examples/hello.ez
```

Start the interactive shell:

```powershell
python main.py --repl
```

Check syntax:

```powershell
python main.py --check examples/hello.ez
```

Format a source file:

```powershell
python main.py --format examples/hello.ez
```

## Language basics

### Output and variables

```ez
text "Hello, world!"
set player to "Alex"
set score to 100
text player
text score + 25
```

### Input

```ez
ask "What is your name?" and save as name
text "Hello, " + name
```

### Conditions

```ez
if score is greater than 50:
    text "You passed!"
else:
    text "Try again!"
```

Supported comparisons: `is`, `is not`, `is greater than`, `is less than`, `is equal to`, `>`, `<`, `>=`, `<=`.

### Loops

```ez
repeat 3 times:
    text "Hello!"

set count to 1
while count is less than 4:
    text count
    set count to count + 1
```

### Functions

```ez
function greet(name):
    text "Hello, " + name
    return "done"

set result to greet("EzScript")
```

### Lists and dictionaries

```ez
set games to ["BeamNG", "CS2", "Rocket League"]
text games[0]
append(games, "Geometry Dash")

set player to {"name": "Alex", "score": 42}
text player["name"]
```

### Modules

Place `.ez` modules in the project's `libraries/` folder:

```ez
import math
text square(5)
```

### Files

File access is limited to the project folder:

```ez
write_file("notes.txt", "Hello from EzScript")
text read_file("notes.txt")
text exists("notes.txt")
```

## Built-in functions

`length`, `upper`, `lower`, `str`, `number`, `integer`, `round`, `abs`, `min`, `max`, `sum`, `range`, `sqrt`, `floor`, `ceil`, `contains`, `append`, `remove`, `read_file`, `write_file`, `exists`, `json_parse`, `json_stringify`.

## Project layout

- `core/` — lexer, parser, syntax tree, runtime, environment and errors
- `libraries/` — reusable EzScript modules
- `tools/` — formatter and debugger helpers
- `examples/` — runnable example programs
- `tests/` — automated tests
- `docs/` — language documentation

## Tests

```powershell
python -m unittest discover -s tests -v
```

## Safety and limitations

EzScript evaluates expressions through a restricted expression evaluator; it does not execute arbitrary Python statements. File functions are sandboxed to the project folder. Infinite loops and excessive recursion are limited.

This 1.0 foundation supports variables, expressions, conditions, loops, functions, lists, dictionaries, input/output, project-local file operations, and `.ez` module imports. It does not currently include a browser engine, GUI toolkit, network stack, native compiler, or third-party package manager.

## License

MIT. See [LICENSE](LICENSE).
