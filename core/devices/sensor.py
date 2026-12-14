from core.devices.base_device import Device
from core.registry import register_device


@register_device("motion_sensor")
class MotionSensor(Device):
    """
    A motion sensor.

    turn_on()/turn_off() arm or disarm the sensor itself, keeping the
    same Device interface as every other device. Actual motion
    readings come from trigger_motion() — called by the simulation
    engine to feed in new sensor data, since a sensor can't trigger
    its own motion, the environment does.
    """

    def __init__(self, device_id: str, name: str, room: str):
        super().__init__(device_id, name, room)
        self.active = True
        self.motion_detected = False

    def turn_on(self) -> None:
        self.active = True

    def turn_off(self) -> None:
        self.active = False
        self.motion_detected = False

    def trigger_motion(self, detected: bool) -> None:
        """Simulate a new reading coming from the physical sensor."""
        if self.active:
            self.motion_detected = detected

    def get_state(self) -> dict:
        return {"active": self.active, "motion_detected": self.motion_detected}
