import pytest

from core.errors import (
    UnknownActionError,
    UnknownTargetError,
    UnknownVariableError,
    ValidationError,
)
from core.house import build_default_house
from core.language.parser import parse
from core.language.validator import Validator


def validate(text):
    house = build_default_house()
    Validator(house).validate(parse(text))
    return house


@pytest.mark.parametrize(
    "text",
    [
        "IF temperature_livingroom > 28 THEN turn_on(AC_livingroom)",
        "IF motion_detected AND door_open THEN turn_on(hallway_light)",
        "IF time == 22:00 THEN turn_off(all_lights)",
        "IF door_open THEN set_brightness(all_lights, 30)",
        "IF door_open OR time > 23:00 THEN set_target_temp(AC_livingroom, 24)",
    ],
)
def test_valid_rules_pass(text):
    validate(text)


@pytest.mark.parametrize(
    "text, error",
    [
        ("IF ghost > 1 THEN turn_on(hallway_light)", UnknownVariableError),
        ("IF door_open AND ghost THEN turn_on(hallway_light)", UnknownVariableError),
        ("IF door_open THEN explode(hallway_light)", UnknownActionError),
        ("IF door_open THEN turn_on(garage_light)", UnknownTargetError),
        ("IF door_open THEN turn_on()", ValidationError),
        ("IF door_open THEN turn_on(22:00)", ValidationError),
        ("IF door_open THEN turn_on(hallway_light, 1)", ValidationError),
        ("IF door_open THEN set_brightness(hallway_light)", ValidationError),
        ("IF door_open THEN set_brightness(front_door, 50)", ValidationError),
        ("IF door_open THEN set_target_temp(all_lights, 20)", ValidationError),
        ("IF door_open THEN set_brightness(hallway_light, ghost)", UnknownVariableError),
    ],
)
def test_invalid_rules_raise(text, error):
    with pytest.raises(error):
        validate(text)


def test_device_used_as_a_variable_gets_a_hint():
    with pytest.raises(UnknownVariableError, match="it is a device"):
        validate("IF hallway_light THEN turn_off(hallway_light)")


def test_validation_does_not_change_any_device():
    house = validate("IF door_open THEN turn_on(all_lights)")
    assert house.get_device("hallway_light").is_on is False
