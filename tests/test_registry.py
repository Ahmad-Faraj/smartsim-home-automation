import inspect

import pytest

from core.devices.light import Light
from core.devices.lock import Lock
from core.devices.sensor import MotionSensor
from core.devices.thermostat import Thermostat
from core.errors import ActionError, UnknownActionError
from core.registry import (
    get_action,
    get_device_class,
    get_device_kind,
    register_action,
    register_device,
    registered_actions,
    registered_devices,
    unregister_action,
    unregister_device,
)

TEMP_KIND = "test_widget"
TEMP_ACTION = "test_noop"


@pytest.fixture(autouse=True)
def clean_temporary_entries():
    """Remove anything these tests register, so tests stay independent."""
    yield
    if TEMP_KIND in registered_devices():
        unregister_device(TEMP_KIND)
    if TEMP_ACTION in registered_actions():
        unregister_action(TEMP_ACTION)


# ---------- built-in devices ----------

@pytest.mark.parametrize(
    "kind, cls",
    [
        ("light", Light),
        ("thermostat", Thermostat),
        ("lock", Lock),
        ("motion_sensor", MotionSensor),
    ],
)
def test_builtin_devices_are_registered(kind, cls):
    assert get_device_class(kind) is cls


def test_get_device_kind_is_the_reverse_lookup():
    assert get_device_kind(Light) == "light"
    assert get_device_kind(MotionSensor) == "motion_sensor"


def test_get_device_kind_of_unregistered_class_is_none():
    class Stranger:
        pass

    assert get_device_kind(Stranger) is None


def test_unknown_device_kind_raises():
    with pytest.raises(ValueError):
        get_device_class("toaster")


# ---------- register_device ----------

def test_register_device_returns_the_class_unchanged():
    @register_device(TEMP_KIND)
    class Widget:
        pass

    assert get_device_class(TEMP_KIND) is Widget
    assert Widget.__name__ == "Widget"


def test_register_device_duplicate_raises():
    @register_device(TEMP_KIND)
    class First:
        pass

    with pytest.raises(ValueError):
        @register_device(TEMP_KIND)
        class Second:
            pass


def test_unregister_device_allows_registering_again():
    @register_device(TEMP_KIND)
    class First:
        pass

    unregister_device(TEMP_KIND)

    @register_device(TEMP_KIND)
    class Second:
        pass

    assert get_device_class(TEMP_KIND) is Second


def test_unregister_unknown_device_raises():
    with pytest.raises(KeyError):
        unregister_device("never_registered")


def test_registered_devices_returns_a_copy():
    table = registered_devices()
    table["injected"] = object
    assert "injected" not in registered_devices()


# ---------- register_action ----------

def test_register_action_returns_the_function_unchanged():
    @register_action(TEMP_ACTION)
    def noop(devices):
        return "ran"

    assert get_action(TEMP_ACTION) is noop
    assert noop([]) == "ran"


def test_register_action_duplicate_raises():
    @register_action(TEMP_ACTION)
    def first(devices):
        pass

    with pytest.raises(ValueError):
        @register_action(TEMP_ACTION)
        def second(devices):
            pass


def test_unknown_action_raises_unknown_action_error():
    with pytest.raises(UnknownActionError):
        get_action("does_not_exist")


def test_unregister_action():
    @register_action(TEMP_ACTION)
    def noop(devices):
        pass

    unregister_action(TEMP_ACTION)
    with pytest.raises(UnknownActionError):
        get_action(TEMP_ACTION)


def test_registered_actions_returns_a_copy():
    table = registered_actions()
    table["injected"] = print
    assert "injected" not in registered_actions()


# ---------- built-in actions: the whitelist ----------

def test_the_four_builtin_actions_are_registered():
    names = set(registered_actions())
    assert {"turn_on", "turn_off", "set_brightness", "set_target_temp"} <= names


def test_methods_outside_the_whitelist_are_not_actions():
    for name in ("trigger_motion", "get_state", "to_dict", "__init__"):
        with pytest.raises(UnknownActionError):
            get_action(name)


def test_action_parameter_counts_match_their_arguments():
    # (devices, *values): the Validator will count values with inspect.signature
    assert len(inspect.signature(get_action("turn_on")).parameters) == 1
    assert len(inspect.signature(get_action("turn_off")).parameters) == 1
    assert len(inspect.signature(get_action("set_brightness")).parameters) == 2
    assert len(inspect.signature(get_action("set_target_temp")).parameters) == 2


def test_turn_on_and_off_work_on_several_devices():
    lamps = [Light("a", "A", "room"), Light("b", "B", "room")]
    get_action("turn_on")(lamps)
    assert all(lamp.is_on for lamp in lamps)
    get_action("turn_off")(lamps)
    assert not any(lamp.is_on for lamp in lamps)


def test_turn_on_is_polymorphic_across_device_types():
    thermostat = Thermostat("t", "T", "room")
    lock = Lock("l", "L", "room")
    lock.turn_off()  # unlock it first
    get_action("turn_on")([thermostat, lock])
    assert thermostat.is_on is True
    assert lock.is_locked is True


def test_set_brightness_converts_float_to_int():
    lamp = Light("a", "A", "room")
    get_action("set_brightness")([lamp], 50.0)
    assert lamp.brightness == 50
    assert isinstance(lamp.brightness, int)
    assert lamp.is_on is True


def test_set_brightness_out_of_range_becomes_action_error():
    lamp = Light("a", "A", "room")
    with pytest.raises(ActionError):
        get_action("set_brightness")([lamp], 150)


def test_set_brightness_on_unsupported_device_becomes_action_error():
    lock = Lock("l", "L", "room")
    with pytest.raises(ActionError):
        get_action("set_brightness")([lock], 50)


def test_set_target_temp_sets_a_float():
    thermostat = Thermostat("t", "T", "room")
    get_action("set_target_temp")([thermostat], 24)
    assert thermostat.target_temp == 24.0
    assert isinstance(thermostat.target_temp, float)


def test_set_target_temp_on_unsupported_device_becomes_action_error():
    lamp = Light("a", "A", "room")
    with pytest.raises(ActionError):
        get_action("set_target_temp")([lamp], 24)
