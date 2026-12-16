class Planner:
    def __init__(self, llm, workers: dict):
        self.llm = llm
        self.workers = workers

    def run(self, question):
        reply = self.llm.send(question)
        if not reply.startswith("PLAN:"):
            raise ValueError(f"Expected a plan, got: {reply!r}")

        jobs = [j.strip() for j in reply.removeprefix("PLAN:").split("|") if j.strip()]
        if not jobs:
            raise ValueError("Empty plan")
#####################################################################################
# Because my LLM is fake, designing the results and memory was hard for me
# The actual result never is shown or used, so I gave my design idea to 
# claude and it wrote the pipeline for me from here to the end of the script. 
        results = []   # earlier answers, for the dependencies
        lines = []     # final report

        for job in jobs:
            worker_name, task = job.split(":", 1)
            worker_name, task = worker_name.strip(), task.strip()

            if worker_name not in self.workers:
                raise ValueError(f"Unknown worker: {worker_name!r}")

            if results:
                task_to_send = f"{task}. Earlier results: {'; '.join(results)}"
            else:
                task_to_send = task

            print(f"→ {worker_name}: {task_to_send}")
            answer = self.workers[worker_name].run(task_to_send)

            results.append(answer)
            lines.append(f"{worker_name}: {task} → {answer}")

        return "\n".join(lines)  

       
### the test is designed by claude, not me

if __name__ == "__main__":
    from llm import ScriptedLLM
    from agent import Agent
    from tools import Calculator, Clock, Notebook, SaveNote

    nb = Notebook()

    # Worker A: calculator + notes. It gets job 1 and job 3, so its script covers both.
    worker_a = Agent(
        ScriptedLLM([
            "TOOL: calculator 23*47", "FINAL: 23*47 = 1081",          # job 1
            "TOOL: save_note 23*47 = 1081", "FINAL: note saved",       # job 3
        ]),
        [Calculator(), SaveNote(nb)],
    )

    # Worker B: clock. It gets job 2.
    worker_b = Agent(
        ScriptedLLM([
            "TOOL: clock Tokyo", "FINAL: got the Tokyo time",          # job 2
        ]),
        [Clock()],
    )

    planner_llm = ScriptedLLM([
        "PLAN: A: calculate 23*47 | B: time in Tokyo | A: save a note",
    ])

    planner = Planner(planner_llm, {"A": worker_a, "B": worker_b})
    print(planner.run("What is 23*47, the time in Tokyo, and save it?"))
    print(nb.all())
