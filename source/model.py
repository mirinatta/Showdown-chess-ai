import torch
import torch.nn as nn
import torch.nn.functional as F
from encode import N_MOVES

SIZES = {"small": (8, 96), "medium": (12, 160), "large": (20, 256)}

class Block(nn.Module):
    def __init__(self, c):
        super().__init__()
        self.c1 = nn.Conv2d(c, c, 3, padding=1, bias=False)
        self.b1 = nn.BatchNorm2d(c)
        self.c2 = nn.Conv2d(c, c, 3, padding=1, bias=False)
        self.b2 = nn.BatchNorm2d(c)
        self.se = nn.Sequential(nn.Linear(c, c // 8), nn.ReLU(), nn.Linear(c // 8, c), nn.Sigmoid())

    def forward(self, x):
        y = self.b2(self.c2(F.relu(self.b1(self.c1(x)))))
        y = y * self.se(y.mean((2, 3)))[:, :, None, None]
        return F.relu(x + y)

class Chaos(nn.Module):
    def __init__(self, size="medium"):
        super().__init__()
        blocks, c = SIZES[size]
        self.size = size
        self.stem = nn.Sequential(nn.Conv2d(18, c, 3, padding=1, bias=False), nn.BatchNorm2d(c), nn.ReLU())
        self.pos = nn.Parameter(torch.zeros(1, c, 8, 8))
        self.body = nn.Sequential(*[Block(c) for _ in range(blocks)])
        self.q = nn.Conv2d(c, c, 1)
        self.k = nn.Conv2d(c, c, 1)
        self.under = nn.Linear(c, N_MOVES - 4096)
        self.value = nn.Sequential(nn.Conv2d(c, 16, 1), nn.ReLU(), nn.Flatten(),
                                   nn.Linear(1024, 256), nn.ReLU(), nn.Linear(256, 1), nn.Tanh())

    def forward(self, x):
        h = self.body(self.stem(x) + self.pos)
        q, k = self.q(h).flatten(2), self.k(h).flatten(2)
        main = (q.transpose(1, 2) @ k).flatten(1) / q.shape[1] ** 0.5
        return torch.cat([main, self.under(h.mean((2, 3)))], 1), self.value(h).squeeze(1)

def save(model, path, **extra):
    torch.save({"size": model.size, "model": model.state_dict(), **extra}, path)

def load(path, device):
    ck = torch.load(path, map_location=device, weights_only=True)
    m = Chaos(ck["size"]).to(device)
    m.load_state_dict(ck["model"])
    return m, ck
