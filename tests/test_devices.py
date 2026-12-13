import pytest

from core.devices.base_device import Device
from core.devices.light import Light
from core.devices.thermostat import Thermostat
from core.devices.lock import Lock
from core.devices.sensor import MotionSensor
from core.devices.inspector import inspect_device


# ---------- Device (abstract base) ----------

def test_device_cannot_be_instantiated_directly():
    with pytest.raises(TypeError):
        Device("d1", "Generic", "Hall")


# ---------- Light ----------

def test_light_starts_off():
    light = Light("l1", "Living Room Light", "Living Room")
    assert light.is_on is False


def test_light_turn_on_sets_is_on_true():
    light = Light("l1", "Living Room Light", "Living Room", brightness=0)
    light.turn_on()
    assert light.is_on is True
    assert light.brightness > 0


def test_light_turn_off():
    light = Light("l1", "Living Room Light", "Living Room")
    light.turn_on()
    light.turn_off()
    assert light.is_on is False


def test_light_set_brightness_valid():
    light = Light("l1", "Living Room Light", "Living Room")
    light.set_brightness(50)
    assert light.brightness == 50
    assert light.is_on is True


def test_light_set_brightness_zero_turns_off():
    light = Light("l1", "Living Room Light", "Living Room")
    light.set_brightness(0)
    assert light.is_on is False


def test_light_set_brightness_out_of_range_raises():
    light = Light("l1", "Living Room Light", "Living Room")
    with pytest.raises(ValueError):
        light.set_brightness(150)


# ---------- Thermostat ----------

def test_thermostat_defaults():
    t = Thermostat("t1", "Main Thermostat", "Living Room")
    assert t.is_on is False
    assert t.current_temp == 22.0
    assert t.target_temp == 22.0


def test_thermostat_turn_on_off():
    t = Thermostat("t1", "Main Thermostat", "Living Room")
    t.turn_on()
    assert t.is_on is True
    t.turn_off()
    assert t.is_on is False


def test_thermostat_set_target_temp():
    t = Thermostat("t1", "Main Thermostat", "Living Room")
    t.set_target_temp(26)
    assert t.target_temp == 26


def test_thermostat_set_current_temp_independent_of_on_state():
    t = Thermostat("t1", "Main Thermostat", "Living Room")
    t.set_current_temp(30)
    assert t.current_temp == 30
    assert t.is_on is False  # changing the reading doesn't turn it on


# ---------- Lock ----------

def test_lock_starts_locked():
    lock = Lock("k1", "Front Door", "Entrance")
    assert lock.is_locked is True


def test_lock_turn_off_unlocks():
    lock = Lock("k1", "Front Door", "Entrance")
    lock.turn_off()
    assert lock.is_locked is False


def test_lock_turn_on_locks():
    lock = Lock("k1", "Front Door", "Entrance")
    lock.turn_off()
    lock.turn_on()
    assert lock.is_locked is True


# ---------- MotionSensor ----------

def test_sensor_starts_active_and_no_motion():
    sensor = MotionSensor("s1", "Hallway Sensor", "Hallway")
    assert sensor.active is True
    assert sensor.motion_detected is False


def test_sensor_trigger_motion_while_active():
    sensor = MotionSensor("s1", "Hallway Sensor", "Hallway")
    sensor.trigger_motion(True)
    assert sensor.motion_detected is True


def test_sensor_turn_off_disables_and_clears_motion():
    sensor = MotionSensor("s1", "Hallway Sensor", "Hallway")
    sensor.trigger_motion(True)
    sensor.turn_off()
    assert sensor.active is False
    assert sensor.motion_detected is False


def test_sensor_ignores_trigger_when_inactive():
    sensor = MotionSensor("s1", "Hallway Sensor", "Hallway")
    sensor.turn_off()
    sensor.trigger_motion(True)
    assert sensor.motion_detected is False


def test_sensor_turn_on_reactivates():
    sensor = MotionSensor("s1", "Hallway Sensor", "Hallway")
    sensor.turn_off()
    sensor.turn_on()
    assert sensor.active is True


# ---------- Shared behaviour across all device types ----------

@pytest.fixture(params=[
    lambda: Light("l1", "Light", "Room"),
    lambda: Thermostat("t1", "Thermo", "Room"),
    lambda: Lock("k1", "Lock", "Room"),
    lambda: MotionSensor("s1", "Sensor", "Room"),
])
def any_device(request):
    return request.param()


def test_to_dict_contains_identity_fields(any_device):
    data = any_device.to_dict()
    assert data["id"] == any_device.device_id
    assert data["name"] == any_device.name
    assert data["room"] == any_device.room
    assert data["type"] == type(any_device).__name__


def test_to_dict_merges_get_state(any_device):
    data = any_device.to_dict()
    for key, value in any_device.get_state().items():
        assert data[key] == value


def test_inspect_device_returns_expected_keys(any_device):
    info = inspect_device(any_device)
    assert info["type"] == type(any_device).__name__
    assert info["id"] == id(any_device)
    assert info["is_device"] is True
    assert "Device" in info["mro"]
    assert info["state"] == any_device.get_state()
