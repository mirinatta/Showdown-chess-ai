import chess
import numpy as np

N_MOVES = 4096 + 72
FULL = 0xFFFFFFFFFFFFFFFF

def encode(board):
    us = board.turn
    flip = (lambda m: m) if us else chess.flip_vertical
    masks = [flip(int(board.pieces_mask(pt, c))) for c in (us, not us) for pt in chess.PIECE_TYPES]
    for c in (us, not us):
        masks.append(FULL if board.has_kingside_castling_rights(c) else 0)
        masks.append(FULL if board.has_queenside_castling_rights(c) else 0)
    ep = board.ep_square
    masks.append(0 if ep is None else flip(1 << ep))
    return np.array(masks, dtype="<u8").view(np.uint8).copy(), min(board.halfmove_clock, 100)

def decode_planes(packed, halfmove):
    n = len(packed)
    bits = np.unpackbits(packed, axis=1, bitorder="little").reshape(n, 17, 8, 8)
    hm = np.broadcast_to((halfmove / 100.0).reshape(n, 1, 1, 1), (n, 1, 8, 8))
    return np.concatenate([bits, hm], axis=1).astype(np.float32)

def move_index(move, turn):
    f, t = move.from_square, move.to_square
    if not turn:
        f, t = f ^ 56, t ^ 56
    if move.promotion and move.promotion != chess.QUEEN:
        return 4096 + (move.promotion - 2) * 24 + (f % 8) * 3 + (t % 8 - f % 8 + 1)
    return f * 64 + t
