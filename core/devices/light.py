from core.devices.base_device import Device
from core.registry import register_device


@register_device("light")
class Light(Device):
    def __init__(self, device_id: str, name: str, room: str, brightness: int = 100):
        super().__init__(device_id, name, room)
        self.is_on = False
        self.brightness = brightness

    def turn_on(self) -> None:
        self.is_on = True
        if self.brightness == 0:
            self.brightness = 100

    def turn_off(self) -> None:
        self.is_on = False

    def set_brightness(self, value: int) -> None:
        if not 0 <= value <= 100:
            raise ValueError("brightness must be between 0 and 100")
        self.brightness = value
        self.is_on = value > 0

    def get_state(self) -> dict:
        return {"is_on": self.is_on, "brightness": self.brightness}
