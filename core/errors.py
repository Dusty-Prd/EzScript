class EzScriptError(Exception):
    """Base class for all user-facing EzScript errors."""


class EzSyntaxError(EzScriptError):
    pass


class EzRuntimeError(EzScriptError):
    pass


class EzNameError(EzRuntimeError):
    pass


class EzTypeError(EzRuntimeError):
    pass


class ReturnSignal(Exception):
    def __init__(self, value=None):
        self.value = value
