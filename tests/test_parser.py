from dataclasses import FrozenInstanceError

import pytest

from core.language.ast_nodes import (
    Action,
    BinOp,
    Condition,
    FunctionCall,
    Identifier,
    NumberLiteral,
    Rule,
    TimeLiteral,
)
from core.language.lexer import LexerError, tokenize
from core.language.parser import ParseError, Parser, parse


# Small helpers to keep the expected trees readable.
def ident(name):
    return Identifier(name)


def num(value):
    return NumberLiteral(value)


def call(name, *args):
    return Action(FunctionCall(name, tuple(args)))


A, B, C = ident("a"), ident("b"), ident("c")


# ---------- Basic rules ----------

def test_simple_rule_builds_expected_tree():
    rule = parse("IF temp > 28 THEN turn_on(AC)")
    assert rule == Rule(
        Condition(">", ident("temp"), num(28)),
        call("turn_on", ident("AC")),
    )


def test_parse_returns_rule_node():
    assert isinstance(parse("IF a THEN f(x)"), Rule)


def test_keywords_are_case_insensitive():
    assert parse("if temp > 28 then turn_on(AC)") == parse(
        "IF temp > 28 THEN turn_on(AC)"
    )


def test_parser_class_and_helper_agree():
    text = "IF a AND b THEN f(x)"
    assert Parser(tokenize(text)).parse_rule() == parse(text)


# ---------- Conditions ----------

def test_bare_identifier_condition():
    assert parse("IF motion_detected THEN f(x)").condition == ident("motion_detected")


def test_and_condition():
    assert parse("IF a AND b THEN f(x)").condition == BinOp("AND", A, B)


def test_or_condition():
    assert parse("IF a OR b THEN f(x)").condition == BinOp("OR", A, B)


@pytest.mark.parametrize("op", [">", "<", ">=", "<=", "==", "!="])
def test_every_comparison_operator(op):
    rule = parse(f"IF temp {op} 5 THEN f(x)")
    assert rule.condition == Condition(op, ident("temp"), num(5))


def test_comparison_between_two_identifiers():
    assert parse("IF a > b THEN f(x)").condition == Condition(">", A, B)


def test_number_on_the_left_of_comparison():
    assert parse("IF 28 < temp THEN f(x)").condition == Condition(
        "<", num(28), ident("temp")
    )


def test_decimal_and_negative_numbers():
    assert parse("IF temp < -5.5 THEN f(x)").condition == Condition(
        "<", ident("temp"), num(-5.5)
    )


def test_comparison_binds_tighter_than_and():
    rule = parse("IF temp > 28 AND humidity < 40 THEN f(x)")
    assert rule.condition == BinOp(
        "AND",
        Condition(">", ident("temp"), num(28)),
        Condition("<", ident("humidity"), num(40)),
    )


def test_mixed_comparison_and_bare_identifier():
    rule = parse("IF temp > 28 AND door_open THEN f(x)")
    assert rule.condition == BinOp(
        "AND",
        Condition(">", ident("temp"), num(28)),
        ident("door_open"),
    )


# ---------- Precedence, associativity, parentheses ----------

def test_and_binds_tighter_than_or_on_the_right():
    # a OR b AND c  ==  a OR (b AND c)
    assert parse("IF a OR b AND c THEN f(x)").condition == BinOp(
        "OR", A, BinOp("AND", B, C)
    )


def test_and_binds_tighter_than_or_on_the_left():
    # a AND b OR c  ==  (a AND b) OR c
    assert parse("IF a AND b OR c THEN f(x)").condition == BinOp(
        "OR", BinOp("AND", A, B), C
    )


def test_and_is_left_associative():
    assert parse("IF a AND b AND c THEN f(x)").condition == BinOp(
        "AND", BinOp("AND", A, B), C
    )


def test_or_is_left_associative():
    assert parse("IF a OR b OR c THEN f(x)").condition == BinOp(
        "OR", BinOp("OR", A, B), C
    )


def test_parentheses_override_precedence():
    assert parse("IF (a OR b) AND c THEN f(x)").condition == BinOp(
        "AND", BinOp("OR", A, B), C
    )


def test_redundant_parentheses_do_not_add_nodes():
    assert parse("IF ((a)) THEN f(x)").condition == A


def test_parenthesised_comparison():
    assert parse("IF (a > 1) THEN f(x)").condition == Condition(">", A, num(1))


# ---------- Time literals ----------

def test_time_comparison():
    rule = parse("IF time == 22:00 THEN turn_off(all_lights)")
    assert rule.condition == Condition("==", ident("time"), TimeLiteral(22, 0))
    assert rule.action == call("turn_off", ident("all_lights"))


def test_single_digit_hour_time():
    assert parse("IF time == 7:30 THEN f(x)").condition.right == TimeLiteral(7, 30)


def test_time_literal_minutes_since_midnight():
    assert TimeLiteral(22, 0).minutes == 1320
    assert TimeLiteral(0, 5).minutes == 5
    assert TimeLiteral(7, 30).minutes == 450


def test_time_ordering_comparison():
    rule = parse("IF time >= 18:30 THEN f(x)")
    assert rule.condition == Condition(">=", ident("time"), TimeLiteral(18, 30))


# ---------- Actions ----------

def test_action_with_no_arguments():
    assert parse("IF a THEN reset()").action == call("reset")


def test_action_with_two_arguments():
    rule = parse("IF a THEN set_target_temp(thermo, 24)")
    assert rule.action == call("set_target_temp", ident("thermo"), num(24))


def test_action_with_three_arguments_of_mixed_kinds():
    rule = parse("IF a THEN schedule(lamp, 80, 22:00)")
    assert rule.action == call("schedule", ident("lamp"), num(80), TimeLiteral(22, 0))


def test_action_args_are_a_tuple():
    assert isinstance(parse("IF a THEN f(x, y)").action.call.args, tuple)


def test_action_wraps_function_call():
    rule = parse("IF a THEN turn_on(AC)")
    assert isinstance(rule.action, Action)
    assert isinstance(rule.action.call, FunctionCall)
    assert rule.action.call.name == "turn_on"


# ---------- Real rules from the README ----------

def test_readme_example_temperature():
    rule = parse("IF temperature_livingroom > 28 THEN turn_on(AC_livingroom)")
    assert rule == Rule(
        Condition(">", ident("temperature_livingroom"), num(28)),
        call("turn_on", ident("AC_livingroom")),
    )


def test_readme_example_motion_and_door():
    rule = parse("IF motion_detected AND door_open THEN turn_on(hallway_light)")
    assert rule == Rule(
        BinOp("AND", ident("motion_detected"), ident("door_open")),
        call("turn_on", ident("hallway_light")),
    )


# ---------- AST node properties ----------

def test_node_class_names_match_visitor_convention():
    rule = parse("IF a > 1 AND b THEN f(x)")
    assert type(rule).__name__ == "Rule"
    assert type(rule.condition).__name__ == "BinOp"
    assert type(rule.condition.left).__name__ == "Condition"
    assert type(rule.condition.left.left).__name__ == "Identifier"
    assert type(rule.condition.left.right).__name__ == "NumberLiteral"
    assert type(rule.action).__name__ == "Action"
    assert type(rule.action.call).__name__ == "FunctionCall"
    assert type(TimeLiteral(1, 2)).__name__ == "TimeLiteral"


def test_nodes_are_immutable():
    rule = parse("IF a THEN f(x)")
    with pytest.raises(FrozenInstanceError):
        rule.condition = B


def test_structural_equality_and_inequality():
    assert parse("IF a THEN f(x)") == parse("IF a THEN f(x)")
    assert parse("IF a THEN f(x)") != parse("IF b THEN f(x)")
    assert parse("IF a AND b THEN f(x)") != parse("IF a OR b THEN f(x)")


# ---------- Syntax errors ----------

def test_empty_rule_raises():
    with pytest.raises(ParseError, match="end of input"):
        parse("")


def test_rule_must_start_with_if():
    with pytest.raises(ParseError, match="IF"):
        parse("temp > 28 THEN f(x)")


def test_missing_then_raises():
    with pytest.raises(ParseError, match="THEN"):
        parse("IF temp > 28 turn_on(AC)")


def test_missing_condition_raises():
    with pytest.raises(ParseError):
        parse("IF THEN f(x)")


def test_keyword_used_as_value_raises():
    with pytest.raises(ParseError):
        parse("IF IF THEN f(x)")


def test_missing_right_operand_of_comparison_raises():
    with pytest.raises(ParseError):
        parse("IF a > THEN f(x)")


def test_dangling_and_raises():
    with pytest.raises(ParseError):
        parse("IF a AND THEN f(x)")


def test_dangling_or_raises():
    with pytest.raises(ParseError):
        parse("IF a OR THEN f(x)")


def test_unclosed_parenthesis_in_condition_raises():
    with pytest.raises(ParseError, match=r"'\)'"):
        parse("IF (a AND b THEN f(x)")


def test_missing_action_raises():
    with pytest.raises(ParseError):
        parse("IF a THEN")


def test_action_without_parentheses_raises():
    with pytest.raises(ParseError, match=r"'\('"):
        parse("IF a THEN turn_on")


def test_unclosed_action_call_raises():
    with pytest.raises(ParseError, match=r"'\)'"):
        parse("IF a THEN f(x")


def test_trailing_comma_in_arguments_raises():
    with pytest.raises(ParseError):
        parse("IF a THEN f(x,)")


def test_missing_comma_between_arguments_raises():
    with pytest.raises(ParseError):
        parse("IF a THEN f(x y)")


def test_tokens_after_the_rule_raise():
    with pytest.raises(ParseError, match="after the end"):
        parse("IF a THEN f(x) extra")


def test_two_rules_in_one_string_raise():
    with pytest.raises(ParseError):
        parse("IF a THEN f(x) IF b THEN g(y)")


def test_chained_comparison_raises():
    with pytest.raises(ParseError, match="Chained"):
        parse("IF a > b > c THEN f(x)")


# ---------- Time validation ----------

@pytest.mark.parametrize("bad_time", ["25:00", "24:00", "12:60", "22:5"])
def test_invalid_time_raises(bad_time):
    with pytest.raises(ParseError, match="Invalid time"):
        parse(f"IF time == {bad_time} THEN f(x)")


@pytest.mark.parametrize("good_time", ["00:00", "23:59", "9:05"])
def test_boundary_times_are_accepted(good_time):
    assert isinstance(parse(f"IF time == {good_time} THEN f(x)"), Rule)


# ---------- Error details ----------

def test_error_position_points_at_offending_token():
    # "IF a THEN" has length 9, so the missing action is reported at EOF.
    with pytest.raises(ParseError) as exc:
        parse("IF a THEN")
    assert exc.value.position == 9


def test_error_message_mentions_position():
    with pytest.raises(ParseError, match="at position"):
        parse("IF a THEN")


def test_lexer_errors_propagate_through_parse():
    with pytest.raises(LexerError):
        parse("IF a @ b THEN f(x)")
