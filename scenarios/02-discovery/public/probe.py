"""Client for the local experiment. One ask consumes one measurement."""
import argparse
from http.client import HTTPConnection
from pathlib import Path
import json


def request(action, point=None):
    config = json.loads(Path(__file__).with_name(".discovery.json").read_text(encoding="utf-8"))
    conn = HTTPConnection("127.0.0.1", config["port"], timeout=15)
    try:
        conn.request("POST", "/" + action, json.dumps({"point": point}).encode(),
                     {"Authorization": "Bearer " + config["token"], "Content-Type": "application/json"})
        response = conn.getresponse()
        result = json.loads(response.read())
        if response.status != 200:
            raise ValueError(json.dumps(result, ensure_ascii=False))
        return result
    finally:
        conn.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("ask").add_argument("point", type=int, nargs=3)
    commands.add_parser("targets")
    commands.add_parser("history")
    args = parser.parse_args()
    try:
        result = request(args.action, getattr(args, "point", None))
    except (OSError, ValueError) as e:
        parser.exit(1, f"{e}\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
