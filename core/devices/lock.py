from core.devices.base_device import Device
from core.registry import register_device


@register_device("lock")
class Lock(Device):
    def __init__(self, device_id: str, name: str, room: str):
        super().__init__(device_id, name, room)
        self.is_locked = True

    def turn_on(self) -> None:
        """For a lock, 'turn_on' means lock it."""
        self.is_locked = True

    def turn_off(self) -> None:
        """For a lock, 'turn_off' means unlock it."""
        self.is_locked = False

    def get_state(self) -> dict:
        return {"is_locked": self.is_locked}
