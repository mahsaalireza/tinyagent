from abc import ABC, abstractmethod
import operator
from datetime import datetime
from zoneinfo import ZoneInfo, available_timezones
from pathlib import Path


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


class Notebook:
    def __init__(self):
        self.texts = []

    def add_text(self, text):
        self.texts.append(text)
        return self.texts

    def all(self):
        return self.texts


class SaveNote(Tool):
    def __init__(self, notebook):
        super().__init__("save_note")
        self.notebook = notebook

    def run(self, tool_input):
        self.notebook.add_text(tool_input)
        return "Saved."


class RecallNotes(Tool):
    def __init__(self, notebook):
        super().__init__("recall_notes")
        self.notebook = notebook

    def run(self, tool_input):
        notes = self.notebook.all()
        if len(notes) != 0:
            notes = "\n".join(notes)
            return notes
        return "No notes yet."

class FileReader(Tool):
    def __init__(self, safe_folder):
        super().__init__("file_reader")
        self.base = Path(safe_folder).resolve()

    def run(self, tool_input):
        target = (self.base / tool_input).resolve()

        if not target.is_relative_to(self.base):        
            raise ValueError(f"Access denied: {tool_input!r}")

        if not target.is_file():                 
            raise ValueError(f"File not found: {tool_input!r}")

        text = target.read_text(encoding="utf-8")

        return text if text else ("empty file.")
        






if __name__ == "__main__":
    reader = FileReader("files")
    print(reader.run("hello.txt"))     # Hello from tinyagent!
    reader.run("../tools.py")          # ValueError (outside)
    reader.run("nope.txt")             # ValueError (not found)
