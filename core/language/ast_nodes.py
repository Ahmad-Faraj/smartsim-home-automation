"""
AST node definitions for the SmartSim rule language — Lab 8 & 9 concept:
abstract syntax trees.

The parser builds a tree of these nodes from the token stream. The class
NAMES matter: the interpreter dispatches on them with
getattr(self, f"visit_{type(node).__name__}"), so every node class has a
matching visit_<ClassName> method there.

All nodes are frozen dataclasses, which gives us structural equality
(Rule(...) == Rule(...)) for free — handy for testing the parser.
"""

from dataclasses import dataclass


class Node:
    """Common base class for every AST node."""


# ---------- Expressions ----------

@dataclass(frozen=True)
class Identifier(Node):
    """A name: a sensor/variable (temperature_livingroom) or a device (AC)."""
    name: str


@dataclass(frozen=True)
class NumberLiteral(Node):
    value: float


@dataclass(frozen=True)
class TimeLiteral(Node):
    """A time of day such as 22:00."""
    hour: int
    minute: int

    @property
    def minutes(self) -> int:
        """Minutes since midnight — makes times comparable with < and >."""
        return self.hour * 60 + self.minute


@dataclass(frozen=True)
class Condition(Node):
    """A comparison: left op right, where op is one of > < >= <= == !=."""
    op: str
    left: Node
    right: Node


@dataclass(frozen=True)
class BinOp(Node):
    """A logical operation: left op right, where op is "AND" or "OR"."""
    op: str
    left: Node
    right: Node


# ---------- Actions ----------

@dataclass(frozen=True)
class FunctionCall(Node):
    """A call such as turn_on(AC) or set_target_temp(thermo, 24)."""
    name: str
    args: tuple


@dataclass(frozen=True)
class Action(Node):
    """The THEN part of a rule. Wraps a FunctionCall."""
    call: FunctionCall


# ---------- Root ----------

@dataclass(frozen=True)
class Rule(Node):
    """A complete rule: IF <condition> THEN <action>."""
    condition: Node
    action: Action
