import ollama
from time import time
import util


"""
TODO:
"""

configs = util.get_configs()

class Ai:
  is_processing_user_message = False
  cycle_time = configs.getint("ai", "cycle_time")
  cycle_offset = 0
  last_cycle_time = -1
  model = configs.get("ollama", "model")
  memory: list[ollama.Message] = [ollama.Message(role="system", content=util.get_prompt("charter"))]
  client = ollama.Client(host=configs.get("ollama", "host"))

  def __init__(self):
    try:
      print("Testing Ollama server connection")
      self.client.list()
    except Exception as e:
      print("Failed to connect to Ollama server:", e)
      raise

  def _remove_useless_ts(self) -> None:
    """
    Removes redundant consecutive clock messages from self.memory, keeping only the latest in each series.
    """
    if not self.memory:
      return
      
    result: list[ollama.Message] = []
    
    for i, msg in enumerate(self.memory):
      is_clock = msg["role"] == "clock"
      
      # If this is a clock message
      if is_clock:
        # If the next message is also a clock, skip this one
        if i < len(self.memory) - 1 and self.memory[i + 1]["role"] == "clock":
          continue
          
      # Add non-clock messages or the last clock in a series
      result.append(msg)
    # print(f"Memory: {result}")
    self.memory = result

  def _is_cycle_due(self):
    if self.is_processing_user_message:
      return False

    now = time()
    delta = now - self.last_cycle_time - self.cycle_offset
    ready = delta >= self.cycle_time
    if ready:
      offset = delta - self.cycle_time
      self.cycle_offset = self.cycle_time if offset > self.cycle_time else offset
      self.last_cycle_time = now
    return ready

  def process(self, events: list[ollama.Message]):
    if not self._is_cycle_due():
      return False
    for event in events:
      self.memory.append(event)
    self._remove_useless_ts()

    response: ollama.ChatResponse = self.client.chat(model=self.model, messages=self.memory)
    if response["message"]["content"] != "":
      print(f"\033[31m[{self.model}]\033[0m: {response["message"]["content"]}\n")
    self.memory.append(ollama.Message(role="assistant", content=response["message"]["content"]))
    print("[SYSTEM]: Tick")
    return True

  def user_message(self):
    print("Processing user message")
