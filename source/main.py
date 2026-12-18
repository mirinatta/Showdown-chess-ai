import os, sys
import chess
import torch
import tkinter as tk
from gui import App
from ai import ShowdownAI
from model import load

def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

if __name__ == "__main__":
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    model_path = sys.argv[1] if len(sys.argv) > 1 else resource_path("chaos_best.pt")
    search = ShowdownAI(load(model_path, dev)[0], dev, aggression=1.5)
    root = tk.Tk()
    app = App(root, search)
    app.new(chess.BLACK)
    root.mainloop()
