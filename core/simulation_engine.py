"""
Simulation engine - moves the clock and feeds readings into the House.

It has no thread of its own. Time only advances when tick() is called, so the
behaviour is fully predictable and easy to test. In the web app the browser
calls tick() while the simulation is playing.
"""

import math

MINUTES_PER_DAY = 24 * 60
MAX_TICK_MINUTES = MINUTES_PER_DAY


class SimulationEngine:
    def __init__(self, house):
        self.house = house

    # ---------- public API ----------

    def step(self) -> list:
        """Run the rules once without moving the clock."""
        return self.house.run_rules()

    def tick(self, minutes: int = 1) -> list:
        """Advance the clock one minute at a time, running the rules each minute.

        Going minute by minute means a rule such as `time == 22:00` is never
        skipped, however big the tick is. The clock wraps after 23:59.
        Returns the ExecutionResults of every rule that fired.
        """
        # bool is a subclass of int, so it has to be rejected explicitly.
        if isinstance(minutes, bool) or not isinstance(minutes, int):
            raise ValueError("minutes must be a whole number")
        if not 1 <= minutes <= MAX_TICK_MINUTES:
            raise ValueError(f"minutes must be between 1 and {MAX_TICK_MINUTES}")

        fired = []
        for _ in range(minutes):
            now = self.house.get_variable("time")
            self.house.set_variable("time", (now + 1) % MINUTES_PER_DAY)
            fired.extend(self.step())
        return fired

    def simulate(self, variable: str, value) -> list:
        """Change one environment variable, then run the rules.

        "time" takes a "HH:MM" string, on/off variables take a bool and numeric
        variables take a number. An invalid value raises ValueError and changes
        nothing. An unknown name raises UnknownVariableError.
        """
        current = self.house.get_variable(variable)

        if variable == "time":
            self.house.set_time(*self._parse_time(value))
        elif isinstance(current, bool):
            if not isinstance(value, bool):
                raise ValueError(f"{variable} must be true or false")
            self.house.set_variable(variable, value)
        else:
            self.house.set_variable(variable, self._parse_number(variable, value))

        return self.step()

    # ---------- input checks ----------

    @staticmethod
    def _parse_time(value) -> tuple:
        """'22:05' -> (22, 5). The range is checked by House.set_time."""
        if isinstance(value, str):
            hour, separator, minute = value.partition(":")
            digits = hour + minute
            if (
                separator
                and len(hour) in (1, 2)
                and len(minute) == 2
                and digits.isascii()
                and digits.isdigit()
            ):
                return int(hour), int(minute)
        raise ValueError('time must be a string like "22:00"')

    @staticmethod
    def _parse_number(variable: str, value) -> float:
        error = ValueError(f"{variable} must be a finite number")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise error
        try:
            number = float(value)
        except OverflowError:
            raise error from None
        if not math.isfinite(number):
            raise error
        return number
