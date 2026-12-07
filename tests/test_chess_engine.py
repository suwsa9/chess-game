import unittest

import chess

from ChessEngine import GameState


class GameStateTests(unittest.TestCase):
    def setUp(self):
        self.game = GameState()

    def test_initial_position_has_twenty_legal_moves(self):
        self.assertEqual(len(self.game.get_valid_moves()), 20)

    def test_illegal_move_does_not_change_position_or_history(self):
        before = self.game.board.fen()

        self.assertFalse(self.game.make_move(chess.Move.from_uci("e2e5")))

        self.assertEqual(self.game.board.fen(), before)
        self.assertEqual(self.game.move_log, [])

    def test_invalid_move_input_is_reported(self):
        with self.assertRaises(TypeError):
            self.game.make_move(None)
        with self.assertRaises(ValueError):
            self.game.make_move(chess.Move(64, chess.E4))

    def test_capture_is_applied_and_logged(self):
        for uci in ("e2e4", "d7d5", "e4d5"):
            self.assertTrue(self.game.make_move(chess.Move.from_uci(uci)))

        self.assertEqual(self.game.board.piece_at(chess.D5), chess.Piece(chess.PAWN, True))
        self.assertEqual(self.game.move_log[-1], "exd5")

    def test_castling_moves_the_king_and_rook(self):
        self.game.board.set_fen("r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1")

        self.assertTrue(self.game.make_move(chess.Move.from_uci("e1g1")))

        self.assertEqual(self.game.board.piece_at(chess.G1), chess.Piece(chess.KING, True))
        self.assertEqual(self.game.board.piece_at(chess.F1), chess.Piece(chess.ROOK, True))

    def test_en_passant_removes_the_captured_pawn(self):
        self.game.board.set_fen("4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1")

        self.assertTrue(self.game.make_move(chess.Move.from_uci("e5d6")))

        self.assertEqual(self.game.board.piece_at(chess.D6), chess.Piece(chess.PAWN, True))
        self.assertIsNone(self.game.board.piece_at(chess.D5))

    def test_pawn_promotes_to_queen_by_default(self):
        self.game.board.set_fen("7k/P7/8/8/8/8/8/7K w - - 0 1")

        self.assertTrue(self.game.make_move(chess.Move.from_uci("a7a8")))

        self.assertEqual(self.game.board.piece_at(chess.A8), chess.Piece(chess.QUEEN, True))

    def test_checkmate_is_detected(self):
        for uci in ("f2f3", "e7e5", "g2g4", "d8h4"):
            self.assertTrue(self.game.make_move(chess.Move.from_uci(uci)))

        self.assertEqual(self.game.game_status(), "Checkmate - Black wins")

    def test_undo_and_reset_keep_history_in_sync(self):
        self.assertTrue(self.game.make_move(chess.Move.from_uci("e2e4")))
        self.assertTrue(self.game.undo_move())
        self.assertEqual(self.game.move_log, [])
        self.assertEqual(self.game.board.fen(), chess.Board().fen())
        self.assertFalse(self.game.undo_move())

        self.game.make_move(chess.Move.from_uci("d2d4"))
        self.game.reset()
        self.assertEqual(self.game.move_log, [])
        self.assertEqual(self.game.board.fen(), chess.Board().fen())


if __name__ == "__main__":
    unittest.main()
