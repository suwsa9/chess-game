from pathlib import Path

import chess
import pygame

from ChessEngine import GameState


BOARD_SIZE = 600
SQUARE_SIZE = BOARD_SIZE // 8
MARGIN = 20
PANEL_WIDTH = 250
WINDOW_WIDTH = MARGIN * 3 + BOARD_SIZE + PANEL_WIDTH
WINDOW_HEIGHT = MARGIN * 2 + BOARD_SIZE
LIGHT_SQUARE = (238, 216, 192)
DARK_SQUARE = (112, 82, 67)
HIGHLIGHT = (246, 232, 118)
LEGAL_DOT = (74, 120, 81)
PANEL_COLOR = (35, 38, 42)
TEXT_COLOR = (240, 240, 235)


def load_piece_images():
    asset_dir = Path(__file__).resolve().parent / "chess-pieces"
    images = {}
    for color in ("w", "b"):
        for piece in "KQRBNP":
            image_name = f"{color}{piece if piece != 'P' else 'p'}.png"
            image = pygame.image.load(str(asset_dir / image_name)).convert_alpha()
            images[f"{color}{piece}"] = pygame.transform.smoothscale(
                image, (SQUARE_SIZE - 8, SQUARE_SIZE - 8)
            )
    return images


def square_at_position(position):
    # convert a board pixel position to a python-chess square
    x, y = position
    column = (x - MARGIN) // SQUARE_SIZE
    row = (y - MARGIN) // SQUARE_SIZE
    if not (0 <= column < 8 and 0 <= row < 8):
        return None
    return chess.square(column, 7 - row)


def draw_board(screen, game, images, selected_square, legal_moves, fonts):
    # render the board, pieces, selected move, and legal destinations
    board_left = MARGIN
    board_top = MARGIN
    last_move = game.board.peek() if game.board.move_stack else None
    move_squares = (
        {last_move.from_square, last_move.to_square} if last_move else set()
    )

    for row in range(8):
        for column in range(8):
            square = chess.square(column, 7 - row)
            rect = pygame.Rect(
                board_left + column * SQUARE_SIZE,
                board_top + row * SQUARE_SIZE,
                SQUARE_SIZE,
                SQUARE_SIZE,
            )
            color = LIGHT_SQUARE if (row + column) % 2 == 0 else DARK_SQUARE
            if square in move_squares or square == selected_square:
                color = HIGHLIGHT
            pygame.draw.rect(screen, color, rect)

            piece = game.board.piece_at(square)
            if piece:
                color_code = "w" if piece.color else "b"
                image = images[f"{color_code}{piece.symbol().upper()}"]
                screen.blit(image, image.get_rect(center=rect.center))

            if square == selected_square:
                for move in legal_moves:
                    if move.from_square != selected_square:
                        continue
                    target = chess.square_file(move.to_square)
                    target_row = 7 - chess.square_rank(move.to_square)
                    center = (
                        board_left + target * SQUARE_SIZE + SQUARE_SIZE // 2,
                        board_top + target_row * SQUARE_SIZE + SQUARE_SIZE // 2,
                    )
                    target_piece = game.board.piece_at(move.to_square)
                    if target_piece or game.board.is_en_passant(move):
                        pygame.draw.circle(
                            screen, LEGAL_DOT, center, SQUARE_SIZE // 2 - 5, 4
                        )
                    else:
                        pygame.draw.circle(screen, LEGAL_DOT, center, 8)

    for column, file_name in enumerate("abcdefgh"):
        label = fonts["small"].render(file_name, True, TEXT_COLOR)
        screen.blit(
            label,
            (
                board_left + column * SQUARE_SIZE + SQUARE_SIZE - 16,
                board_top + BOARD_SIZE + 2,
            ),
        )
    for row in range(8):
        label = fonts["small"].render(str(8 - row), True, TEXT_COLOR)
        screen.blit(
            label,
            (board_left - 15, board_top + row * SQUARE_SIZE + 3),
        )


def draw_panel(screen, game, fonts):
    # render game status, move history, and keyboard controls
    panel_left = MARGIN * 2 + BOARD_SIZE
    panel = pygame.Rect(panel_left, MARGIN, PANEL_WIDTH, BOARD_SIZE)
    pygame.draw.rect(screen, PANEL_COLOR, panel, border_radius=8)

    status = game.game_status()
    status_surface = fonts["body"].render(status, True, TEXT_COLOR)
    screen.blit(status_surface, (panel_left + 16, MARGIN + 18))

    screen.blit(
        fonts["heading"].render("Moves", True, TEXT_COLOR),
        (panel_left + 16, MARGIN + 62),
    )
    first_move = max(0, len(game.move_log) - 24)
    first_move += first_move % 2
    for index in range(first_move, len(game.move_log), 2):
        move_number = index // 2 + 1
        white_move = game.move_log[index]
        black_move = (
            game.move_log[index + 1] if index + 1 < len(game.move_log) else ""
        )
        text = f"{move_number:>2}. {white_move:<8} {black_move}"
        move_surface = fonts["small"].render(text, True, TEXT_COLOR)
        y = MARGIN + 100 + ((index - first_move) // 2) * 19
        screen.blit(move_surface, (panel_left + 16, y))

    controls_y = MARGIN + BOARD_SIZE - 70
    screen.blit(
        fonts["small"].render("Z  Undo last move", True, TEXT_COLOR),
        (panel_left + 16, controls_y),
    )
    screen.blit(
        fonts["small"].render("R  New game", True, TEXT_COLOR),
        (panel_left + 16, controls_y + 24),
    )


def run_game():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Chess")
    clock = pygame.time.Clock()
    fonts = {
        "heading": pygame.font.SysFont("arial", 24, bold=True),
        "body": pygame.font.SysFont("arial", 18, bold=True),
        "small": pygame.font.SysFont("arial", 15),
    }

    game = GameState()
    images = load_piece_images()
    selected_square = None
    running = True

    while running:
        legal_moves = game.get_valid_moves()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game.reset()
                    selected_square = None
                elif event.key == pygame.K_z:
                    game.undo_move()
                    selected_square = None
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                square = square_at_position(event.pos)
                if square is None:
                    selected_square = None
                    continue

                if selected_square is not None:
                    matching_moves = [
                        move
                        for move in legal_moves
                        if move.from_square == selected_square
                        and move.to_square == square
                    ]
                    if matching_moves:
                        move = next(
                            (
                                candidate
                                for candidate in matching_moves
                                if candidate.promotion == chess.QUEEN
                            ),
                            matching_moves[0],
                        )
                        game.make_move(move)
                        selected_square = None
                        continue

                piece = game.board.piece_at(square)
                if piece and piece.color == game.board.turn:
                    selected_square = square
                else:
                    selected_square = None

        screen.fill((24, 26, 29))
        draw_board(screen, game, images, selected_square, legal_moves, fonts)
        draw_panel(screen, game, fonts)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    run_game()