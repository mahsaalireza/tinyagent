from abc import ABC, abstractmethod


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
        m,n = tool_input.split('*')
        m,n = int(m),int(n)
        return str(m*n)




if __name__ == "__main__":
    calc = Calculator()
    print(calc.name, calc.run("23*47"))
        



