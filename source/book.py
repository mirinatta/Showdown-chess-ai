import chess

LINES = [
    "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nf6 Ng5 h6 Nxf7 Kxf7 Nf3",
    "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Nd7 Ng5 Ngf6 Bd3 e6 N1f3 h6 Nxe6",
    "e4 c6 d4 d5 Nc3 dxe4 Nxe4 Bf5 Ng3 Bg6 h4 h6 Nf3 Nd7 h5 Bh7 Bd3",
]

def build_book():
    book = {}
    for line in LINES:
        board = chess.Board()
        for san in line.split():
            move = board.parse_san(san)
            if board.turn == chess.WHITE:
                book.setdefault(board.epd(), move)
            board.push(move)
    return book
