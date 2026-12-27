def inspect_variables(interpreter):
    """Return a safe snapshot of current global variables."""
    return dict(interpreter.runtime.environment.values)
