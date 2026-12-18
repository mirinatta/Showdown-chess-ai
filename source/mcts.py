import math, time
import numpy as np
import torch
from encode import encode, decode_planes, move_index

class Node:
    __slots__ = ("p", "n", "w", "kids")
    def __init__(self, p):
        self.p, self.n, self.w, self.kids = p, 0, 0.0, None

class Search:
    def __init__(self, model, device, aggression=1.0, batch=32, cpuct=1.8):
        self.model, self.dev, self.aggr, self.batch, self.cpuct = model.eval(), device, aggression, batch, cpuct

    @torch.no_grad()
    def evaluate(self, boards):
        x, hm = zip(*[encode(b) for b in boards])
        t = torch.from_numpy(decode_planes(np.stack(x), np.array(hm, np.float32))).to(self.dev)
        logits, v = self.model(t)
        return logits.float().cpu().numpy(), v.cpu().numpy()

    def expand(self, node, board, logits):
        moves = list(board.legal_moves)
        l = np.array([logits[move_index(m, board.turn)] for m in moves])
        for i, m in enumerate(moves):
            if board.gives_check(m):
                l[i] += 0.35 * self.aggr
            elif board.is_capture(m):
                l[i] += 0.15 * self.aggr
        p = np.exp(l - l.max())
        node.kids = {m: Node(float(q)) for m, q in zip(moves, p / p.sum())}

    def select(self, node):
        s = math.sqrt(node.n + 1)
        fpu = -(node.w / node.n if node.n else 0) - 0.2
        return max(node.kids.items(), key=lambda kv: (kv[1].w / kv[1].n if kv[1].n else fpu)
                   + self.cpuct * kv[1].p * s / (1 + kv[1].n))

    def run(self, board, nodes=1600, seconds=None):
        root, t0, done, depth = Node(1.0), time.time(), 0, 0
        self.expand(root, board, self.evaluate([board])[0][0])
        while done < nodes and (seconds is None or time.time() - t0 < seconds):
            pending, seen = [], set()
            for _ in range(min(self.batch, nodes - done)):
                node, b, path = root, board.copy(), [root]
                while node.kids:
                    move, node = self.select(node)
                    b.push(move)
                    path.append(node)
                depth = max(depth, len(path) - 1)
                over = b.is_checkmate() or b.is_stalemate() or b.is_insufficient_material() or b.can_claim_draw()
                if not over and id(node) in seen:
                    break
                for q in path:
                    q.n += 1
                    q.w -= 1
                done += 1
                if over:
                    mate = b.is_checkmate()

                    v = -1.0 if mate else (-0.2 if b.turn == board.turn else 0.2)
                    self.backup(path, v)
                else:
                    seen.add(id(node))
                    pending.append((node, b, path))
            if pending:
                logits, values = self.evaluate([b for _, b, _ in pending])
                for (node, b, path), l, v in zip(pending, logits, values):
                    self.expand(node, b, l)
                    self.backup(path, float(v))
        return root, depth

    @staticmethod
    def backup(path, v):
        for node in reversed(path):
            v = -v
            node.w += 1 + v

    def best(self, board, nodes=1600, seconds=None, temperature=0.0):
        root, depth = self.run(board, nodes, seconds)
        moves = list(root.kids)
        n = np.array([root.kids[m].n for m in moves], np.float64)
        if temperature > 0 and n.sum():
            p = (n / n.max()) ** (1 / temperature)
            move = moves[np.random.choice(len(moves), p=p / p.sum())]
        else:
            move = max(moves, key=lambda m: (root.kids[m].n, root.kids[m].p))
        pv, node = [move], root.kids[move]
        value = node.w / node.n if node.n else 0.0
        while node.kids:
            m, node = max(node.kids.items(), key=lambda kv: kv[1].n)
            if not node.n:
                break
            pv.append(m)
        return move, value, pv, depth
