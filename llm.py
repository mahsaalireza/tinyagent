import random

class ScriptedLLM:
    def __init__(self, replies):
        self.replies = replies
        self.counter = 0

    def send(self,prompt):
        if self.counter<len(self.replies):
            response =  self.replies[self.counter]
            self.counter+=1
            return response
        raise RuntimeError("Script exhausted")
            