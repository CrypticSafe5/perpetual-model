from ai import Ai
from time import time, sleep
import ollama
import util

ai = Ai()
events: list[ollama.Message] = []
configs = util.get_configs()
cycle_time = configs.getint("app", "cycle_time")
carry_over = None

while True:
  sleep(cycle_time)
  events = util.append_event(events, "system", f"Epoch time: {time()}")
  print(events)

  user_input = util.get_user_input(carry_over)
  if user_input is not None:
    if carry_over is not None:
      carry_over = None
    else:
      print(f"\033[32m[USER]\033[0m: {user_input}\n")
    events = util.append_event(events, "user", user_input)

  processed = ai.process(events)
  if not processed and user_input is not None:
    carry_over = events.pop()
    continue
  elif not processed:
    continue

  events = []
