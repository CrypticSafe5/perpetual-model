import ollama
import os
from configparser import ConfigParser


def get_configs():
  configs = ConfigParser()
  configs.read("./configs.ini")
  return configs

def get_prompt(name: str) -> str:
  filename = f"./prompts/{name}.md"
  if not os.path.exists(filename):
    raise ValueError("Invalid prompt name")
  with open(filename, "r") as f:
    prompt = f.read()
  return prompt

def get_user_input(override: ollama.Message | None) -> str | None:
  if override is not None:
    return override["content"]

  with open("./input.txt", "r+") as f:
    comment = f.read()

    if comment == "":
      return None

    f.seek(0)
    f.truncate()
    return comment

def append_event(events: list[ollama.Message], role: str, content: str) -> list[ollama.Message]:
  new_message = ollama.Message(role=role, content=content)
  return events + [new_message]
