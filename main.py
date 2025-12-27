import json
from enum import Enum

from fastapi import Body, FastAPI, Response


class Priority(Enum):
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"


class Tasks:
    def __init__(self, path):
        self.path = path
        self.tasks = self._read()
        self.id = self.tasks[-1].get("id", 0) if self.tasks else 0

    def _read(self):
        try:
            with open(self.path, "r", encoding="utf-8") as file:
                return [json.loads(line.strip()) for line in file if line.strip()]
        except FileNotFoundError:
            return []

    def _write(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("\n".join(json.dumps(task) for task in self.tasks))

    def add(self, title: str, priority: Priority):
        self.id += 1
        self.tasks.append(
            {
                "title": title,
                "priority": getattr(priority, "value", priority),
                "isDone": False,
                "id": self.id,
            }
        )
        self._write()

    def get(self):
        return self.tasks

    def complete(self, id: int) -> bool:
        for task in self.tasks:
            if task.get("id") == id:
                task["isDone"] = True
                self._write()
                return True
        return False


tasks = Tasks("tasks.txt")
app = FastAPI()


@app.post("/tasks")
def add(title: str = Body(...), priority: Priority = Body(...)):
    tasks.add(title, priority)
    return Response(status_code=200)


@app.post("/tasks/{id}/complete")
def complete(id: int):
    if not tasks.complete(id):
        return Response(status_code=404)
    return Response(status_code=200)


@app.get("/tasks")
def get():
    return tasks.get()
