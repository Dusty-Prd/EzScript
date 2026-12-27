from .errors import EzNameError


class Environment:
    def __init__(self, parent=None):
        self.values = {}
        self.parent = parent

    def define(self, name, value):
        self.values[name] = value

    def set(self, name, value):
        if name in self.values:
            self.values[name] = value
        elif self.parent is not None and self.parent.contains(name):
            self.parent.set(name, value)
        else:
            self.values[name] = value

    def get(self, name):
        if name in self.values:
            return self.values[name]
        if self.parent is not None:
            return self.parent.get(name)
        raise EzNameError(f"Unknown name '{name}'")

    def contains(self, name):
        return name in self.values or (
            self.parent is not None and self.parent.contains(name)
        )
