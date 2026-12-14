"""
The House — owns the devices, the environment variables and the clock.

Rules never touch devices directly. They talk to the House:

  * Condition identifiers (temperature_livingroom, door_open, time...) are
    VARIABLES: readings from the environment, stored in the House.
  * Action targets (AC_livingroom, all_lights) are DEVICES or auto-built
    GROUPS, resolved with resolve_targets().
  * A variable can be BOUND to a callback, so changing it also updates a
    device (first-class functions, Lab 5):

        house.bind("temperature_livingroom", ac.set_current_temp)

Time is the variable "time", stored as minutes since midnight - the same
unit as TimeLiteral.minutes, so `time == 22:00` is just an int comparison.
"""

from collections import deque

# Importing the device modules runs their @register_device decorators.
import core.devices.light  # noqa: F401
import core.devices.lock  # noqa: F401
import core.devices.sensor  # noqa: F401
import core.devices.thermostat  # noqa: F401
from core.errors import UnknownTargetError, UnknownVariableError
from core.registry import get_device_class, get_device_kind

LOG_LIMIT = 100


def format_time(minutes: int) -> str:
    """480 -> '08:00'."""
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


class House:
    def __init__(self):
        self.devices: dict = {}          # device_id -> Device
        self._kinds: dict = {}           # device_id -> registered kind
        self._variables: dict = {}       # name -> value
        self._bindings: dict = {}        # name -> [callback, ...]
        self.log = deque(maxlen=LOG_LIMIT)
        self.declare_variable("time", 0)

    # ---------- devices ----------

    def add_device(self, device, kind: str = None):
        if device.device_id in self.devices:
            raise ValueError(f"Device {device.device_id!r} already exists")
        if kind is None:
            kind = get_device_kind(type(device)) or type(device).__name__.lower()
        self.devices[device.device_id] = device
        self._kinds[device.device_id] = kind
        return device

    def create_device(self, kind: str, device_id: str, name: str, room: str, **kwargs):
        """Build a device through the registry and add it to the house."""
        cls = get_device_class(kind)
        return self.add_device(cls(device_id, name, room, **kwargs), kind)

    def get_device(self, device_id: str):
        try:
            return self.devices[device_id]
        except KeyError:
            raise UnknownTargetError(f"Unknown device {device_id!r}") from None

    def groups(self) -> dict:
        """Auto groups, one per device kind present: all_lights, all_locks..."""
        result: dict = {}
        for device_id, kind in self._kinds.items():
            result.setdefault(f"all_{kind}s", []).append(device_id)
        return result

    def resolve_targets(self, name: str) -> list:
        """A device id gives [device]; a group name gives all its devices."""
        if name in self.devices:
            return [self.devices[name]]
        group = self.groups().get(name)
        if group is not None:
            return [self.devices[device_id] for device_id in group]
        raise UnknownTargetError(f"Unknown device or group {name!r}")

    # ---------- variables ----------

    def declare_variable(self, name: str, value=0) -> None:
        self._variables[name] = value
        self._bindings.setdefault(name, [])

    def has_variable(self, name: str) -> bool:
        return name in self._variables

    def get_variable(self, name: str):
        try:
            return self._variables[name]
        except KeyError:
            raise UnknownVariableError(f"Unknown variable {name!r}") from None

    def set_variable(self, name: str, value) -> None:
        old = self.get_variable(name)
        self._variables[name] = value
        if value != old:
            for callback in list(self._bindings[name]):
                callback(value)

    def bind(self, name: str, callback) -> None:
        """Call `callback(new_value)` whenever the variable changes."""
        self.get_variable(name)  # raises if it does not exist
        self._bindings[name].append(callback)

    @property
    def variables(self) -> dict:
        """A copy of all variables."""
        return dict(self._variables)

    # ---------- clock ----------

    def set_time(self, hour: int, minute: int = 0) -> None:
        if not (0 <= hour <= 23 and 0 <= minute <= 59):
            raise ValueError("time must be between 00:00 and 23:59")
        self.set_variable("time", hour * 60 + minute)

    @property
    def time_text(self) -> str:
        return format_time(self.get_variable("time"))

    # ---------- activity log ----------

    def log_event(self, message: str) -> None:
        self.log.append({"time": self.time_text, "message": message})

    # ---------- state for the UI ----------

    def snapshot(self) -> dict:
        return {
            "time": self.time_text,
            "devices": [device.to_dict() for device in self.devices.values()],
            "groups": self.groups(),
            "variables": self.variables,
            "log": list(self.log),
        }


def build_default_house() -> House:
    """A ready-made house so the README example rules work by name."""
    house = House()

    house.create_device("light", "light_livingroom", "Living Room Light", "livingroom")
    house.create_device("light", "hallway_light", "Hallway Light", "hallway")
    ac = house.create_device("thermostat", "AC_livingroom", "Living Room AC", "livingroom")
    house.create_device("lock", "front_door", "Front Door Lock", "hallway")
    motion = house.create_device("motion_sensor", "hallway_sensor", "Hallway Motion Sensor", "hallway")

    house.declare_variable("temperature_livingroom", ac.current_temp)
    house.bind("temperature_livingroom", ac.set_current_temp)

    house.declare_variable("motion_detected", False)
    house.bind("motion_detected", lambda value: motion.trigger_motion(bool(value)))

    house.declare_variable("door_open", False)

    house.set_time(8, 0)
    return house
