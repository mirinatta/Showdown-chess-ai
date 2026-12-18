import os, queue, sys, threading
import tkinter as tk
from tkinter import ttk, messagebox
import chess

S, M = 80, 24
LIGHT, DARK = "#f0d9b5", "#b58863"
HIGHLIGHT, ARROW = "#bf4040", "#c23232"
GLYPH = {1: "♟", 2: "♞", 3: "♝", 4: "♜", 5: "♛", 6: "♚"}
LEVELS = {"Easy": 0.3, "Medium": 1.0, "Strong": 3.0, "Maximum": 10.0}

class App:
    def __init__(self, root, search):
        self.root, self.search = root, search
        self.board, self.sel, self.gen, self.busy = chess.Board(), None, 0, False
        self.human = chess.WHITE
        self.highlights, self.arrows, self.right_start = set(), [], None
        self.results, self.lock = queue.Queue(), threading.Lock()
        root.title("Showdown")
        root.configure(bg="#262421")
        root.resizable(False, False)
        self.cv = tk.Canvas(root, width=8 * S + 2 * M, height=8 * S + 2 * M, bg="#262421", highlightthickness=0)
        self.cv.grid(row=0, column=0)
        self.cv.bind("<Button-1>", self.click)
        self.cv.bind("<Button-3>", self.right_down)
        self.cv.bind("<ButtonRelease-3>", self.right_up)
        side = tk.Frame(root, bg="#262421", padx=12, pady=M)
        side.grid(row=0, column=1, sticky="ns")
        label = dict(bg="#262421", fg="white")
        tk.Label(side, text="Showdown", font=("DejaVu Sans", 22, "bold"), bg="#262421", fg="#e0533d").pack()
        self.status = tk.Label(side, font=("DejaVu Sans", 11), width=26, wraplength=240, **label)
        self.status.pack(pady=8)
        tk.Label(side, text="Strength", **label).pack()
        self.level = ttk.Combobox(side, values=list(LEVELS), state="readonly")
        self.level.set("Medium")
        self.level.pack(pady=4)
        for text, cmd in (("New game (White)", lambda: self.new(chess.WHITE)),
                          ("New game (Black)", lambda: self.new(chess.BLACK)),
                          ("Undo move", self.undo)):
            ttk.Button(side, text=text, command=cmd).pack(fill="x", pady=2)
        tk.Label(side, text="Right-click a square to mark it,\ndrag to draw an arrow.",
                justify="left", font=("DejaVu Sans", 9), **label).pack(pady=(10, 0))
        self.history = tk.Text(side, width=28, height=16, bg="#1b1a18", fg="white", relief="flat",
                               font=("DejaVu Sans Mono", 11), wrap="word", state="disabled")
        self.history.pack(pady=10)
        self.refresh()
        self.poll()

    def xy(self, sq):
        f, r = chess.square_file(sq), chess.square_rank(sq)
        if not self.human:
            f, r = 7 - f, 7 - r
        return M + f * S, M + (7 - r) * S

    def square_at(self, x, y):
        f, r = (x - M) // S, 7 - (y - M) // S
        if not (0 <= f < 8 and 0 <= r < 8):
            return None
        if not self.human:
            f, r = 7 - f, 7 - r
        return chess.square(int(f), int(r))

    def clear_marks(self):
        self.highlights.clear()
        self.arrows.clear()

    def refresh(self):
        c, b = self.cv, self.board
        c.delete("all")
        last = b.peek() if b.move_stack else None
        targets = [m.to_square for m in b.legal_moves if m.from_square == self.sel]
        for sq in chess.SQUARES:
            x, y = self.xy(sq)
            color = LIGHT if (chess.square_file(sq) + chess.square_rank(sq)) % 2 else DARK
            if last and sq in (last.from_square, last.to_square):
                color = "#cdd26a"
            if sq in self.highlights:
                color = HIGHLIGHT
            if sq == self.sel:
                color = "#7fa650"
            if b.is_check() and sq == b.king(b.turn):
                color = "#e0533d"
            c.create_rectangle(x, y, x + S, y + S, fill=color, width=0)
            p = b.piece_at(sq)
            if p:
                fill, edge = ("#ffffff", "#000000") if p.color else ("#111111", "#dddddd")
                font = ("DejaVu Sans", -62)
                for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                    c.create_text(x + S / 2 + dx, y + S / 2 + dy, text=GLYPH[p.piece_type], font=font, fill=edge)
                c.create_text(x + S / 2, y + S / 2, text=GLYPH[p.piece_type], font=font, fill=fill)
            if sq in targets:
                r = 36 if p else 11
                c.create_oval(x + S/2 - r, y + S/2 - r, x + S/2 + r, y + S/2 + r, width=4,
                              outline="#4d7c2f", fill="" if p else "#4d7c2f")
        for i in range(8):
            file, rank = "abcdefgh"[i if self.human else 7 - i], str(8 - i if self.human else i + 1)
            c.create_text(M + i * S + S / 2, 8 * S + M + M / 2, text=file, fill="white")
            c.create_text(M / 2, M + i * S + S / 2, text=rank, fill="white")
        for a, bq in self.arrows:
            x1, y1 = self.xy(a)
            x2, y2 = self.xy(bq)
            x1, y1, x2, y2 = x1 + S/2, y1 + S/2, x2 + S/2, y2 + S/2
            dx, dy = x2 - x1, y2 - y1
            dist = max((dx * dx + dy * dy) ** 0.5, 1e-6)
            pull = S * 0.3
            x1, y1 = x1 + dx / dist * pull, y1 + dy / dist * pull
            x2, y2 = x2 - dx / dist * pull, y2 - dy / dist * pull
            c.create_line(x1, y1, x2, y2, fill=ARROW, width=10, arrow=tk.LAST,
                          arrowshape=(22, 26, 10), capstyle="round")
        moves = chess.Board().variation_san(b.move_stack) if b.move_stack else ""
        self.history.config(state="normal")
        self.history.delete("1.0", "end")
        self.history.insert("end", moves)
        self.history.see("end")
        self.history.config(state="disabled")
        if b.is_game_over(claim_draw=True):
            res = b.result(claim_draw=True)
            text = "Draw" if res == "1/2-1/2" else ("You win!" if (res == "1-0") == self.human else "Showdown wins")
            self.status.config(text=f"{text} ({res})")
        else:
            self.status.config(text="Your turn" if b.turn == self.human else "Showdown is thinking…")

    def click(self, e):
        b = self.board
        if self.busy or b.turn != self.human or b.is_game_over(claim_draw=True):
            return
        sq = self.square_at(e.x, e.y)
        if sq is None:
            return
        moves = [m for m in b.legal_moves if m.from_square == self.sel and m.to_square == sq]
        if moves:
            move = moves[0]
            if move.promotion:
                move.promotion = self.ask_promotion()
            b.push(move)
            self.sel = None
            self.clear_marks()
            self.refresh()
            self.think()
        else:
            p = b.piece_at(sq)
            self.sel = sq if p and p.color == self.human else None
            self.refresh()

    def right_down(self, e):
        self.right_start = self.square_at(e.x, e.y)

    def right_up(self, e):
        end = self.square_at(e.x, e.y)
        start, self.right_start = self.right_start, None
        if start is None or end is None:
            return
        if start == end:
            self.highlights.symmetric_difference_update({start})
        else:
            pair = (start, end)
            if pair in self.arrows:
                self.arrows.remove(pair)
            else:
                self.arrows.append(pair)
        self.refresh()

    def ask_promotion(self):
        win = tk.Toplevel(self.root)
        win.title("Promote pawn")
        win.transient(self.root)
        choice = tk.IntVar(value=chess.QUEEN)
        for piece in (chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT):
            tk.Button(win, text=GLYPH[piece], font=("DejaVu Sans", 32),
                      command=lambda p=piece: (choice.set(p), win.destroy())).pack(side="left")
        win.wait_visibility()
        win.grab_set()
        self.root.wait_window(win)
        return choice.get()

    def think(self):
        if self.board.is_game_over(claim_draw=True):
            return
        self.busy = True
        gen, board, seconds = self.gen, self.board.copy(), LEVELS[self.level.get()]
        def work():
            try:
                with self.lock:
                    temp = 0.3 if board.ply() < 12 else 0.0
                    self.results.put((gen, self.search.best(board, seconds, temperature=temp)[0], None))
            except Exception as err:
                self.results.put((gen, None, err))
        threading.Thread(target=work, daemon=True).start()

    def poll(self):
        while not self.results.empty():
            gen, move, err = self.results.get()
            if gen != self.gen:
                continue
            self.busy = False
            if err:
                messagebox.showerror("Error", str(err))
            else:
                self.board.push(move)
                self.clear_marks()
                self.refresh()
        self.root.after(100, self.poll)

    def new(self, color):
        self.gen += 1
        self.board, self.sel, self.busy, self.human = chess.Board(), None, False, color
        self.clear_marks()
        self.refresh()
        if color == chess.BLACK:
            self.think()

    def undo(self):
        self.gen += 1
        self.busy, self.sel = False, None
        if self.board.move_stack:
            self.board.pop()
        while self.board.move_stack and self.board.turn != self.human:
            self.board.pop()
        self.clear_marks()
        self.refresh()
        if self.board.turn != self.human:
            self.think()
