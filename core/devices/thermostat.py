from core.devices.base_device import Device
from core.registry import register_device


@register_device("thermostat")
class Thermostat(Device):
    def __init__(
        self,
        device_id: str,
        name: str,
        room: str,
        current_temp: float = 22.0,
        target_temp: float = 22.0,
    ):
        super().__init__(device_id, name, room)
        self.is_on = False
        self.current_temp = current_temp
        self.target_temp = target_temp

    def turn_on(self) -> None:
        self.is_on = True

    def turn_off(self) -> None:
        self.is_on = False

    def set_target_temp(self, value: float) -> None:
        self.target_temp = value

    def set_current_temp(self, value: float) -> None:
        """Used by the simulation engine to feed in a new sensor reading."""
        self.current_temp = value

    def get_state(self) -> dict:
        return {
            "is_on": self.is_on,
            "current_temp": self.current_temp,
            "target_temp": self.target_temp,
        }
