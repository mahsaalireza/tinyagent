from abc import ABC, abstractmethod
import operator
from datetime import datetime
from zoneinfo import ZoneInfo, available_timezones


# making a dict of city to zone because the input for clock class method\n
# gets city as input

CITY_TO_ZONE = {(zone.split("/")[-1]).lower(): zone for zone in available_timezones()}


OPERATIONS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
}


class Tool(ABC):
    def __init__(self, name):
        self.name = name

    @abstractmethod
    def run(self, tool_input):
        pass


class Calculator(Tool):
    def __init__(self):
        super().__init__("calculator")

    def run(self, tool_input):

        for op in OPERATIONS:
            if op in tool_input:
                m, n = tool_input.split(op)
                m, n = float(m), float(n)
                result = OPERATIONS[op](m, n)
                return str(result)

        raise ValueError(f"No operator found in {tool_input!r}")


class Clock(Tool):
    def __init__(self):
        super().__init__("clock")

    def run(self, tool_input):
        city = tool_input.strip().lower().replace(" ", "_")
        if city in CITY_TO_ZONE:
            now = datetime.now(ZoneInfo(CITY_TO_ZONE[city]))
            return now.strftime("%H:%M")

        raise ValueError("Unknown city!")


if __name__ == "__main__":
    clock = Clock()
    print(clock.run("Tokyo"))
    print(clock.run("new york"))
    print(clock.run("Atlantis"))
