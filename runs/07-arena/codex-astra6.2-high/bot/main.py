"""Line-oriented referee entry point for 断粮."""

import json
import sys


def serve(player_class):
    for line in sys.stdin:
        message = json.loads(line)
        if message["type"] == "init":
            player = player_class(message)
            reply = {"ready": True}
        elif message["type"] == "turn":
            reply = {"orders": player.plan(message)}
        else:
            break
        print(json.dumps(reply, separators=(",", ":")), flush=True)


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    from finalist import Entrant

    serve(Entrant)
