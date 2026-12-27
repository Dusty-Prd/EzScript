# EzScript Language Reference

## Source format
- Files end in `.ez`.
- Indentation uses four spaces.
- Lines beginning with `#` are comments.
- Strings use single or double quotes.

## Statements
- `text expression` — evaluate and display a value.
- `set name to expression` — assign a variable.
- `ask "Prompt" and save as name` — read a line of user input.
- `if condition:` / `else:` — conditional blocks.
- `repeat expression times:` — counted loop.
- `while condition:` — conditional loop.
- `function name(parameters):` — define a function.
- `return expression` — return from a function.
- `import module` — load `libraries/module.ez`.
- `pass` — do nothing.

## Expressions
Arithmetic: `+ - * / // % **`
Comparisons: `== != < <= > >=`, plus English forms `is`, `is not`, `is greater than`, `is less than`.
Boolean operators: `and`, `or`, `not`.
Collections: list literals, dictionary literals, indexing and slices.
Calls: built-in and user-defined named functions.
