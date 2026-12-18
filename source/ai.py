import chess
from mcts import Search
from book import build_book

def mates(board):
    found = []
    for move in list(board.legal_moves):
        board.push(move)
        if board.is_checkmate():
            found.append(move)
        board.pop()
    return found

class ShowdownAI(Search):
    book = build_book()

    def best(self, board, seconds, temperature=0.0):
        if board.turn == chess.WHITE and board.epd() in self.book:
            return (self.book[board.epd()],)
        win = mates(board)
        if win:
            return (win[0],)
        root, _ = self.run(board, nodes=10**9, seconds=seconds)
        ranked = sorted(root.kids, key=lambda m: (root.kids[m].n, root.kids[m].p), reverse=True)
        for move in ranked:
            board.push(move)
            unsafe = bool(mates(board))
            board.pop()
            if not unsafe:
                return (move,)
        return (ranked[0],)
