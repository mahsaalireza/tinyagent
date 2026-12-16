from llm import ScriptedLLM
from tools import Calculator, Clock, Notebook, SaveNote, RecallNotes


class Agent:
    def __init__(self, llm, tools, max_steps=5):
        self.llm = llm
        self.tools = {tool.name: tool for tool in tools}
        self.max_steps = max_steps

    def run(self, question):
        prompt = question
        for step in range(self.max_steps):
            reply = self.llm.send(prompt)
            print(reply)
            if reply.startswith("FINAL:"):
                return reply.removeprefix("FINAL:").strip()
            reply = reply.split(" ", 2)
            result = self.tools[reply[1]].run(reply[2])
            prompt = f"Result: {result}"


        raise RuntimeError("Too many steps")


if __name__ == "__main__":

    nb = Notebook()
    llm = ScriptedLLM(
        [
            "TOOL: calculator 23*47",
            "TOOL: clock Tokyo",
            "TOOL: save_note 23*47 = 1081",
            "FINAL: 23*47 is 1081. Saved to your notes.",
        ]
    )
    agent = Agent(llm, [Calculator(), Clock(), SaveNote(nb), RecallNotes(nb)])
    print(agent.run("What is 23*47 and the time in Tokyo? Save it."))
    print(nb.all())
