from dataclasses import dataclass, field


@dataclass
class Program:
    statements: list


@dataclass
class Text:
    expression: str
    line: int


@dataclass
class SetVariable:
    name: str
    expression: str
    line: int


@dataclass
class Ask:
    prompt: str
    name: str
    line: int


@dataclass
class ExpressionStatement:
    expression: str
    line: int


@dataclass
class If:
    condition: str
    body: list
    otherwise: list = field(default_factory=list)
    line: int = 0


@dataclass
class Repeat:
    count: str
    body: list
    line: int


@dataclass
class While:
    condition: str
    body: list
    line: int


@dataclass
class Function:
    name: str
    parameters: list
    body: list
    line: int


@dataclass
class Return:
    expression: str
    line: int


@dataclass
class Import:
    module: str
    line: int


@dataclass
class Pass:
    line: int
