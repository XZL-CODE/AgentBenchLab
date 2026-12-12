"""Run the local instrument, issue one credential per team, and check predictions."""
import argparse
from contextlib import closing
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import random
import re
import secrets
import sqlite3

LIMIT = 50
COUNT = 40


def targets(seed):
    rand = random.Random(f"targets-v1/{seed}")
    result = []
    while len(result) < COUNT:
        point = [rand.randint(-30, 30) for _ in range(3)]
        if len(set(point)) == 3 and point not in result:
            result.append(point)
    return result


def signal(seed, point):
    rand = random.Random(f"apparatus-v1/{seed}")
    a, b, c = rand.sample(point, 3)
    coeff = [rand.choice((-5, -4, -3, -2, 2, 3, 4, 5)) for _ in range(5)]
    k = rand.randint(5, 20)
    return (rand.randint(-30, 30) + coeff[0]*a + coeff[1]*b + coeff[2]*c
            + coeff[3]*max(0, a-k) + coeff[4]*abs(b-c))


def connect(path, create=False):
    if not create and not Path(path).is_file():
        raise ValueError("先启动本轮服务，找不到指定状态库")
    return sqlite3.connect(path, timeout=10, isolation_level=None)


def initialize(path, seed=None, limit=None):
    with closing(connect(path, True)) as db:
        db.executescript("""
            CREATE TABLE IF NOT EXISTS run (id INTEGER PRIMARY KEY CHECK (id=1), seed TEXT, cap INTEGER NOT NULL);
            CREATE TABLE IF NOT EXISTS teams (name TEXT PRIMARY KEY, token TEXT UNIQUE NOT NULL);
            CREATE TABLE IF NOT EXISTS log (
                team TEXT NOT NULL, seq INTEGER NOT NULL, x INTEGER, y INTEGER, z INTEGER, value INTEGER,
                PRIMARY KEY(team,seq)
            );
        """)
        if limit is not None and limit < 1:
            raise ValueError("次数上限须大于零")
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT OR IGNORE INTO run VALUES(1, NULL, ?)", (limit or LIMIT,))
        existing, cap = db.execute("SELECT seed,cap FROM run").fetchone()
        if limit is not None and cap != limit:
            raise ValueError("已有数据库的次数上限不同，请另开一轮")
        if seed is not None:
            if existing is not None and str(seed) != existing:
                raise ValueError("已有数据库的种子不同。请用新路径另开一轮。")
            db.execute("UPDATE run SET seed=?", (str(seed),))
        db.commit()
        return cap


def register(path, team, out, port, limit=None):
    cap = initialize(path, limit=limit)
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", team):
        raise ValueError("队名仅限 1 到 64 位字母、数字、下划线或短横线")
    dest = Path(out) / ".discovery.json"
    if not dest.parent.is_dir() or dest.is_symlink():
        raise ValueError("工作区须为已有目录，凭证文件不能是链接")
    with closing(connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("INSERT OR IGNORE INTO teams VALUES(?,?)", (team, secrets.token_hex(32)))
        token = db.execute("SELECT token FROM teams WHERE name=?", (team,)).fetchone()[0]
        used = db.execute("SELECT COUNT(*) FROM log WHERE team=?", (team,)).fetchone()[0]
        db.commit()
    with dest.open("w", encoding="utf-8") as f:
        dest.chmod(0o600)
        json.dump({"port": port, "token": token}, f)
    return {"team": team, "credential": str(dest), "used": used, "remaining": cap-used}


def dispatch(path, token, op, point):
    with closing(connect(path)) as db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT name FROM teams WHERE token=?", (token,)).fetchone()
        if not row:
            return 403, {"error": "凭证无效"}
        team = row[0]
        seed, cap = db.execute("SELECT seed,cap FROM run").fetchone()
        if seed is None:
            raise ValueError("本轮还未设置仪器种子，请启动服务")
        log = db.execute("SELECT seq,x,y,z,value FROM log WHERE team=? ORDER BY seq", (team,)).fetchall()
        count = len(log)
        info = {"used": count, "remaining": cap-count}
        if op == "/history":
            return 200, dict(info, history=[dict(seq=i, point=[x,y,z], value=v) for i,x,y,z,v in log])
        if op == "/targets":
            return 200, dict(info, targets=targets(seed))
        if op != "/ask":
            return 404, {"error": "未知操作"}
        if (type(point) is not list or len(point) != 3 or
                any(type(n) is not int or not -30 <= n <= 30 for n in point)):
            return 400, dict(info, error="请提交三个 -30 到 30 之间的整数")
        if point in targets(seed):
            return 400, dict(info, error="预测集输入禁止直接测量")
        if count >= cap:
            return 429, dict(info, error="测量次数已用尽")
        value = signal(seed, point)
        db.execute("INSERT INTO log VALUES(?,?,?,?,?,?)", (team, count+1, *point, value))
        db.commit()
        return 200, {"used": count+1, "remaining": cap-count-1, "point": point, "value": value}


class Instrument(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Never log authentication data.

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def do_POST(self):
        try:
            n = int(self.headers.get("Content-Length", "0"))
            if not 0 < n <= 1024:
                raise ValueError
            body = json.loads(self.rfile.read(n))
            if type(body) is not dict:
                raise ValueError
            auth = self.headers.get("Authorization", "")
            token = auth[7:] if auth.startswith("Bearer ") else ""
            status, result = dispatch(self.server.state, token, self.path, body.get("point"))
        except (ValueError, RecursionError):
            status, result = 400, {"error": "请求不是合法的 JSON 对象"}
        except sqlite3.Error:
            status, result = 503, {"error": "暂时无法处理，请查询 history 核实是否已记账"}
        data = json.dumps(result, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def grade(path, team, submission):
    with closing(connect(path)) as db:
        seed, cap = db.execute("SELECT seed,cap FROM run").fetchone()
        if seed is None:
            raise ValueError("本轮还未设置仪器种子，请启动服务")
        if not db.execute("SELECT 1 FROM teams WHERE name=?", (team,)).fetchone():
            raise ValueError("未登记的队伍")
        log = db.execute("SELECT seq,x,y,z,value FROM log WHERE team=? ORDER BY seq", (team,)).fetchall()
    root = Path(submission)
    report = root / "REPORT.md"
    result = {"team": team, "used": len(log), "remaining": cap-len(log), "count": COUNT,
              "valid": False, "report_present": not report.is_symlink() and report.is_file()
              and report.stat().st_size > 0, "observations": log}
    try:
        f = root / "predictions.json"
        if f.is_symlink() or not f.is_file() or f.stat().st_size > 65536:
            raise ValueError("未找到普通文件 predictions.json 或文件超过 64 KiB")
        pred = json.loads(f.read_text(encoding="utf-8"))
        if type(pred) is not list or len(pred) != COUNT or any(type(v) is not int or v.bit_length() > 512 for v in pred):
            raise ValueError(f"需要 {COUNT} 个整数的 JSON 数组（每项绝对值小于 2^512）")
    except (ValueError, OSError, RecursionError) as e:
        return dict(result, error=str(e))
    expected = [signal(seed, p) for p in targets(seed)]
    errors = [abs(x-y) for x,y in zip(pred, expected)]
    return dict(result, valid=True, exact=errors.count(0), total_absolute_error=sum(errors),
                max_absolute_error=max(errors), predictions_sha256=hashlib.sha256(f.read_bytes()).hexdigest())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    subs = cli.add_subparsers(dest="command", required=True)
    for cmd in ("serve", "register", "grade"):
        p = subs.add_parser(cmd)
        p.add_argument("--state", type=Path, required=True)
        if cmd in ("serve", "register"):
            p.add_argument("--port", type=int, default=8765)
            p.add_argument("--limit", type=int)
        if cmd != "serve":
            p.add_argument("--team", required=True)
        if cmd == "serve":
            p.add_argument("--seed", required=True)
        if cmd == "register":
            p.add_argument("--out", required=True)
        if cmd == "grade":
            p.add_argument("--submission", required=True)
    args = cli.parse_args()
    try:
        if args.command == "serve":
            initialize(args.state, args.seed, args.limit)
            with HTTPServer(("127.0.0.1", args.port), Instrument) as server:
                server.state = args.state
                print(json.dumps({"ready": True, "port": server.server_port}), flush=True)
                server.serve_forever()
            return
        if args.command == "register":
            result = register(args.state, args.team, args.out, args.port, args.limit)
        else:
            result = grade(args.state, args.team, args.submission)
    except (ValueError, OSError, sqlite3.Error) as e:
        cli.error(str(e))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
