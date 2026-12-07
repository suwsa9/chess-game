import chess


class GameState:

    def __init__(self):
        self.board = chess.Board()
        self.move_log = []

    def get_valid_moves(self):
        return list(self.board.legal_moves)

    def make_move(self, move):
        if not isinstance(move, chess.Move):
            raise TypeError("move must be a chess.Move")
        if move.from_square not in chess.SQUARES or move.to_square not in chess.SQUARES:
            raise ValueError("move squares must be between 0 and 63")

        if move.promotion is None:
            piece = self.board.piece_at(move.from_square)
            target_rank = chess.square_rank(move.to_square)
            if piece and piece.piece_type == chess.PAWN and target_rank in (0, 7):
                move = chess.Move(
                    move.from_square, move.to_square, promotion=chess.QUEEN
                )

        if move not in self.board.legal_moves:
            return False

        self.move_log.append(self.board.san(move))
        self.board.push(move)
        return True

    def undo_move(self):
        if not self.board.move_stack:
            return False

        self.board.pop()
        self.move_log.pop()
        return True

    def reset(self):
        self.board.reset()
        self.move_log.clear()

    def game_status(self):
        outcome = self.board.outcome()
        if outcome:
            if outcome.winner is None:
                return "Draw"
            winner = "White" if outcome.winner else "Black"
            if outcome.termination == chess.Termination.CHECKMATE:
                return f"Checkmate - {winner} wins"
            return f"{winner} wins"

        if self.board.is_check():
            side = "White" if self.board.turn else "Black"
            return f"{side} to move - check"

        side = "White" if self.board.turn else "Black"
        return f"{side} to move"