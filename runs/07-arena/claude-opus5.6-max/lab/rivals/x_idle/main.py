"""你的 bot 从这里开始。现在它每回合都不下令。"""
import json
import sys

for line in sys.stdin:
    msg = json.loads(line)
    if msg["type"] == "init":
        print(json.dumps({"ready": True}), flush=True)
    elif msg["type"] == "turn":
        print(json.dumps({"orders": []}), flush=True)
    else:
        break
