from abc import ABC, abstractmethod
import operator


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


if __name__ == "__main__":
    calc = Calculator()
    print(calc.name, calc.run("7/2"))
