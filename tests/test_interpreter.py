"""Interpreter tests against mock devices and a mock house (duck typing)."""

import pytest

from core.errors import (
    ActionError,
    EvaluationError,
    UnknownActionError,
    UnknownTargetError,
    UnknownVariableError,
    ValidationError,
)
from core.language import ast_nodes
from core.language.interpreter import ExecutionResult, Interpreter, NodeVisitor
from core.language.parser import parse
from core.language.validator import Validator


class FakeDevice:
    def __init__(self, device_id):
        self.device_id = device_id
        self.calls = []

    def turn_on(self):
        self.calls.append("turn_on")

    def turn_off(self):
        self.calls.append("turn_off")

    def set_brightness(self, value):
        self.calls.append(("set_brightness", value))


class FakeHouse:
    def __init__(self, **variables):
        self.variables = variables
        self.lamp = FakeDevice("lamp")

    def get_variable(self, name):
        if name not in self.variables:
            raise UnknownVariableError(name)
        return self.variables[name]

    def resolve_targets(self, name):
        if name != "lamp":
            raise UnknownTargetError(name)
        return [self.lamp]


def run(text, **variables):
    house = FakeHouse(**variables)
    result = Interpreter(house).visit(parse(text))
    return house, result


def condition_of(text, **variables):
    tree = parse(f"IF {text} THEN turn_on(lamp)")
    return Interpreter(FakeHouse(**variables)).evaluate(tree.condition)


# ---------- NodeVisitor ----------

def test_visitor_dispatches_on_the_class_name():
    class Names(NodeVisitor):
        def visit_Identifier(self, node):
            return node.name

    assert Names().visit(ast_nodes.Identifier("x")) == "x"


def test_visitor_without_a_matching_method_raises():
    with pytest.raises(NotImplementedError):
        NodeVisitor().visit(ast_nodes.Identifier("x"))


@pytest.mark.parametrize("visitor", [Interpreter, Validator])
def test_every_node_class_has_a_visit_method(visitor):
    for node_class in ast_nodes.Node.__subclasses__():
        assert hasattr(visitor, f"visit_{node_class.__name__}")


# ---------- conditions ----------

@pytest.mark.parametrize(
    "text, expected",
    [
        ("x > 5", True),
        ("x < 5", False),
        ("x >= 10", True),
        ("x <= 9", False),
        ("x == 10", True),
        ("x != 10", False),
    ],
)
def test_comparisons(text, expected):
    assert condition_of(text, x=10) is expected


@pytest.mark.parametrize(
    "a, b, expected_and, expected_or",
    [
        (True, True, True, True),
        (True, False, False, True),
        (False, True, False, True),
        (False, False, False, False),
    ],
)
def test_and_or_truth_table(a, b, expected_and, expected_or):
    assert condition_of("a AND b", a=a, b=b) is expected_and
    assert condition_of("a OR b", a=a, b=b) is expected_or


def test_and_short_circuits():
    # "missing" does not exist, but it is never read
    assert condition_of("a AND missing", a=False) is False


def test_or_short_circuits():
    assert condition_of("a OR missing", a=True) is True


def test_bare_identifier_is_converted_to_bool():
    assert condition_of("x", x=5) is True
    assert condition_of("x", x=0) is False


def test_time_is_compared_in_minutes():
    assert condition_of("time == 22:00", time=1320) is True
    assert condition_of("time > 22:00", time=1319) is False


def test_incompatible_comparison_raises_evaluation_error():
    with pytest.raises(EvaluationError):
        condition_of("x > 5", x="hot")


def test_unknown_variable_raises():
    with pytest.raises(UnknownVariableError):
        condition_of("ghost > 1")


# ---------- actions ----------

def test_true_rule_calls_the_device():
    house, result = run("IF x > 1 THEN turn_on(lamp)", x=2)
    assert house.lamp.calls == ["turn_on"]
    assert result == ExecutionResult(True, "turn_on", ("lamp",))


def test_false_rule_does_nothing():
    house, result = run("IF x > 1 THEN turn_on(lamp)", x=0)
    assert house.lamp.calls == []
    assert result == ExecutionResult(False)


def test_action_receives_its_values():
    house, _ = run("IF x THEN set_brightness(lamp, 40)", x=True)
    assert house.lamp.calls == [("set_brightness", 40)]


def test_variable_can_be_used_as_a_value():
    house, _ = run("IF x THEN set_brightness(lamp, level)", x=True, level=70)
    assert house.lamp.calls == [("set_brightness", 70)]


@pytest.mark.parametrize(
    "action, error",
    [
        ("explode(lamp)", UnknownActionError),
        ("turn_on(ghost)", UnknownTargetError),
        ("turn_on()", ValidationError),
        ("turn_on(5)", ValidationError),
        ("turn_on(lamp, 5)", ValidationError),
        ("set_brightness(lamp)", ValidationError),
        ("set_target_temp(lamp, 20)", ActionError),
    ],
)
def test_bad_actions_raise(action, error):
    with pytest.raises(error):
        run(f"IF x THEN {action}", x=True)
