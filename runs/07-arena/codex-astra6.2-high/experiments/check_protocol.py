"""Start an isolated submission, check both handshakes, then play both seats."""

from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import arena
import engine


def handshake(folder, side):
    world = engine.make_map(733)
    game = engine.Game(world)
    player = arena.Player(folder)
    try:
        init = {key: world[key] for key in ("nodes", "edges", "bases")}
        init.update(
            type="init", you=side, clock=2.0, cap=engine.CAP, turns=engine.TURNS
        )
        response, used = player.ask(init, arena.READY_LIMIT)
        assert response == {"ready": True} and used < arena.READY_LIMIT
        msg = dict(game.view(), type="turn", clock=0.01)
        response, _ = player.ask(msg, 1.0)
        assert isinstance(response, dict) and isinstance(response.get("orders"), list)
        game.legal(side, response["orders"])
        assert not any(game.rejected) and not player.fault
        player.proc.stdin.write(b'{"type":"end"}\n')
        player.proc.stdin.flush()
        assert player.proc.wait(timeout=2) == 0
        player.reader.join(timeout=2)
        assert player.lines.get_nowait() is None and player.lines.empty()
        return used
    finally:
        player.close()
        player.log.close()


def main():
    with tempfile.TemporaryDirectory(dir=ROOT) as work:
        previous = tempfile.tempdir
        tempfile.tempdir = work
        try:
            folder = Path(work) / "bot"
            folder.mkdir()
            for path in (ROOT / "bot").glob("*.py"):
                shutil.copy2(path, folder)
            assert not arena.lint(folder)
            times = [handshake(folder, side) for side in (0, 1)]
            rival = ROOT / "samples" / "tanchi"
            result = [arena.play(folder, rival, 733), arena.play(rival, folder, 733)]
            for side, game in enumerate(result):
                assert not any(game["fault"]) and not any(game["rejected"])
                assert game["winner"] == side
            assert all(path.suffix == ".py" for path in folder.rglob("*"))
            print(f"Python {sys.version.split()[0]}, ready in {max(times):.3f}s")
            print(
                "Both seats passed low-clock JSON, clean end, and isolated full games"
            )
        finally:
            tempfile.tempdir = previous


if __name__ == "__main__":
    main()
