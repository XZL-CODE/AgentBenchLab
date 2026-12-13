"""为任一方生成候选调令，包括后方集结、扩张和前线攻守。"""


def supplied(board, owner, p, omit=None):
    base = board.bases[p]
    seen = {base}
    queue = [base]
    for u in queue:
        for v in board.adj[u]:
            if owner[v] == p and v != omit and v not in seen:
                seen.add(v)
                queue.append(v)
    return seen


def importance(board, owner, p):
    connected = supplied(board, owner, p)
    weights = {}
    for i in connected:
        if i == board.bases[p]:
            weights[i] = 30
        elif any(owner[j] == 1 - p for j in board.adj[i]):
            cut = connected - supplied(board, owner, p, i)
            weights[i] = sum(board.value[j] for j in cut)
    return weights


class Front:
    def __init__(self, board, owner, army, side, weights):
        self.board = board
        self.owner = owner
        self.army = army
        self.side = side
        self.weights = weights
        self.ours = [i for i, p in enumerate(owner) if p == side]
        self.enemies = [[v for v in row if owner[v] == 1 - side] for row in board.adj]
        self.friends = [[v for v in row if owner[v] == side] for row in board.adj]
        self.line = [i for i in self.ours if self.enemies[i]]
        self.border = [j for j in board.nodes if self.friends[j] and owner[j] != side]
        self.neutral = [j for j in self.border if owner[j] == -1]
        self.enemy = [j for j in self.border if owner[j] != -1]
        self.danger = [sum(army[j] for j in row) for row in self.enemies]
        self.support = [sum(army[j] for j in row) for row in self.friends]
        self.routes = {}
        for goal in self.border:
            # 对同一目标保留每个兵源的距离和第一跳。
            routes = [(goal, 0, goal)]
            seen = {goal}
            for u, d, _ in routes:
                for v in self.friends[u]:
                    if v not in seen:
                        seen.add(v)
                        routes.append((v, d + 1, u))
            self.routes[goal] = routes[1:]

    def logistics(self, expand, focus):
        army = self.army
        left = army.copy()
        moves = []
        scores = {}
        board = self.board
        for j in self.enemy:
            # 每条战线上以邻近兵力差估算增援的紧迫性。
            deficit = army[j] + 0.5 * self.danger[j] - self.support[j]
            weight = min(12, self.weights.get(j, 1))
            scores[j] = 6 + 0.6 * weight + max(-3, min(6, deficit * 0.4))
            if board.bases[self.side] in self.friends[j]:
                scores[j] += 15
        for j in self.neutral:
            scores[j] = 6 * (board.value[j] + 0.5) / (army[j] + 2)
            if self.enemies[j]:
                scores[j] += 2
        if focus is not None:
            scores[focus] += 15

        def send(u, v, n):
            if n and u != v:
                moves.append((u, v, n))
            left[u] -= n

        captured = set()
        # 从安全的后方按到达时间凑足守军加一。未集结完时先往交界处移动。
        for j in sorted(self.neutral, key=scores.get, reverse=True):
            contested = self.enemies[j]
            if not expand and (self.enemy or contested):
                continue
            need = army[j] + 1
            if contested:
                need = max(need, self.danger[j] + 1)
            for u, d, v in self.routes[j]:
                if d > 3 or (d > 1 and self.enemy and scores[j] < 0.8):
                    break
                if self.enemies[u]:
                    free = max(0, left[u] - self.danger[u])
                else:
                    free = left[u]
                if not free:
                    continue
                count = min(need, free)
                if d == 1:
                    # 只在本回合可拿下时才真正对中立出兵。
                    free_now = sum(
                        max(0, left[k] - self.danger[k]) for k in self.friends[j]
                    )
                    if free_now < need:
                        send(u, u, count)
                    else:
                        send(u, j, count)
                        captured.add(j)
                else:
                    send(u, v, count)
                need -= count
                if not need:
                    break
            if j in captured and not contested:
                scores[j] *= 0.15

        best = {}
        for j, weight in scores.items():
            if self.owner[j] < 0 and not self.enemies[j] and self.enemy:
                weight *= 0.25
            for u, d, v in self.routes[j]:
                if not left[u] or self.enemies[u]:
                    continue
                rating = weight / (d + 0.8) ** 1.65
                if u not in best or best[u][0] < rating:
                    best[u] = rating, v
        for u, (_, v) in best.items():
            if self.owner[v] == self.side or v in captured:
                send(u, v, left[u])
        return moves, left

    def actions(self, expand=True, mode="attack", focus=None):
        moves, left = self.logistics(expand, focus)
        incoming = [0] * len(left)
        for _, v, n in moves:
            incoming[v] += n
        if mode == "hold":
            return moves
        priority = {}
        for j in self.enemy:
            weight = self.weights.get(j, 1)
            margin = self.support[j] - self.army[j]
            priority[j] = weight + (5 if margin > 0 else 0) + 0.1 * margin
            if j == focus:
                priority[j] += 100
        for u in self.line:
            if not left[u]:
                continue
            targets = sorted(self.enemies[u], key=priority.get, reverse=True)
            n = left[u]
            if mode in ("guard", "cover") or u == self.board.bases[self.side]:
                # 正面相向出兵可以抵消单个敌军，其余方向需在原地留防。
                reserve = self.danger[u] - self.army[targets[0]] - incoming[u]
                if mode == "guard":
                    reserve = self.danger[u] - incoming[u]
                n -= max(0, reserve)
            if mode == "split" and len(targets) > 1:
                for j in targets[:-1]:
                    count = min(n, self.army[j] + 1)
                    if count > 0:
                        moves.append((u, j, count))
                        n -= count
                targets = targets[-1:]
            if n > 0:
                moves.append((u, targets[0], n))
        return moves

    def protect(self, goal):
        """邻军集中支援一个己方要点，其余战线照常行动。"""
        reinforcements = self.friends[goal]
        moves = [
            (s, t, n)
            for s, t, n in self.actions(False, "cover")
            if s != goal and s not in reinforcements
        ]
        moves.extend((s, goal, self.army[s]) for s in reinforcements if self.army[s])
        return moves

    def candidates(self):
        seen = set()
        base = self.board.bases[self.side]
        enemy_base = self.board.bases[1 - self.side]
        if self.danger[base]:
            moves = self.protect(base)
            seen.add(tuple(sorted(moves)))
            yield moves
        if self.support[enemy_base]:
            moves = self.actions(False, "attack", enemy_base)
            seen.add(tuple(sorted(moves)))
            yield moves
        plans = [
            (True, "attack", None),
            (False, "attack", None),
            (True, "hold", None),
            (True, "guard", None),
            (True, "split", None),
            (False, "hold", None),
            (True, "cover", None),
            (False, "cover", None),
        ]
        plans.extend((True, "attack", j) for j in self.border)
        plans.extend((False, "attack", j) for j in self.enemy)
        for options in plans:
            moves = self.actions(*options)
            key = tuple(sorted(moves))
            if key not in seen:
                seen.add(key)
                yield moves

    def refine(self, moves):
        """试探集中救援或改单个出发点的留兵、增援、分兵方案。"""
        received = [0] * len(self.army)
        for u, v, n in moves:
            if self.owner[v] == self.side:
                received[v] += n
        for u in self.line:
            if self.danger[u] > self.army[u] + received[u] and self.friends[u]:
                yield self.protect(u)
            n = self.army[u]
            if not n:
                continue
            rest = [(s, t, a) for s, t, a in moves if s != u]
            yield rest
            for v in self.enemies[u]:
                yield rest + [(u, v, n)]
                split = self.army[v] + 1
                if split < n:
                    yield rest + [(u, v, split)]
                    for w in self.enemies[u]:
                        if w != v:
                            yield rest + [(u, v, split), (u, w, n - split)]
                cover = self.danger[u] - self.army[v] - received[u]
                if 0 < cover < n:
                    yield rest + [(u, v, n - cover)]
                if len(self.enemies[u]) >= 2:
                    for w in self.enemies[u]:
                        if w != v:
                            # 试探对方可能抽空的点，主力仍与原目标接战。
                            for count in (1, n // 2):
                                if 0 < count < n:
                                    yield rest + [(u, v, n - count), (u, w, count)]
            for v in self.friends[u]:
                if self.danger[v]:
                    yield rest + [(u, v, n)]
                    count = self.danger[v] - received[v]
                    if 0 < count < n:
                        yield rest + [(u, v, count)]
            for v in self.board.adj[u]:
                if self.owner[v] < 0 and n > self.army[v]:
                    yield rest + [(u, v, n)]
