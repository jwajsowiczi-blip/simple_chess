import chess
import pygame

SQUARE_SIZE = 80
BOARD_SIZE = SQUARE_SIZE * 8

LIGHT_SQUARE = (238, 238, 210)
DARK_SQUARE = (118, 150, 86)
HIGHLIGHT_SELECTED = (246, 246, 105)
HIGHLIGHT_LEGAL = (100, 100, 100)

PROMOTION_CHOICES = [
    chess.QUEEN,
    chess.ROOK,
    chess.BISHOP,
    chess.KNIGHT,
]

PROMOTION_LABELS = {
    chess.QUEEN: "Q",
    chess.ROOK: "R",
    chess.BISHOP: "B",
    chess.KNIGHT: "N",
}

board = chess.Board()


def validate_move(move):
    try:
        return move in board.legal_moves
    except ValueError:
        return False

def draw_board():
    for row in range(8):
        for col in range(8):
            if (row + col) % 2 == 0:
                color = LIGHT_SQUARE
            else:
                color = DARK_SQUARE

            if selected_square == chess.square(col, 7 - row):
                color = HIGHLIGHT_SELECTED

            pygame.draw.rect(
                screen,
                color,
                (SQUARE_SIZE * col, SQUARE_SIZE * row, SQUARE_SIZE, SQUARE_SIZE),
            )

def draw_piece(piece, center, label=None):
    cache = getattr(draw_piece, "_cache", None)
    if cache is None:
        cache = {}
        draw_piece._cache = cache

    color_prefix = "w" if piece.color == chess.WHITE else "b"
    filename = f"{color_prefix}{piece.symbol().lower()}.png"
    image = cache.get(filename)
    if image is None:
        image = pygame.image.load(f"bases/{filename}").convert_alpha()
        image = pygame.transform.smoothscale(image, (SQUARE_SIZE, SQUARE_SIZE))
        cache[filename] = image

    rect = image.get_rect(center=center)
    screen.blit(image, rect)


def draw_pieces():
    for square in chess.SQUARES:
        piece = board.piece_at(square)
        if piece is not None:
            col = chess.square_file(square)
            row = 7 - chess.square_rank(square)

            center_x = col * SQUARE_SIZE + SQUARE_SIZE // 2
            center_y = row * SQUARE_SIZE + SQUARE_SIZE // 2
            draw_piece(piece, (center_x, center_y))


def pixel_to_square(pos):
    x, y = pos
    if not (0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE):
        return None
    col = x // SQUARE_SIZE
    row = y // SQUARE_SIZE
    rank = 7 - row
    return chess.square(col, rank)


def promotion(selected_square, clicked_square):
    col = chess.square_file(clicked_square)
    row = 7 - chess.square_rank(clicked_square)

    box_x = col * SQUARE_SIZE
    start_y = row * SQUARE_SIZE
    if start_y + 4 * SQUARE_SIZE > BOARD_SIZE:
        start_y = BOARD_SIZE - 4 * SQUARE_SIZE

    option_rects = []
    for i, piece_type in enumerate(PROMOTION_CHOICES):
        rect = pygame.Rect(box_x, start_y + i * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
        option_rects.append((rect, piece_type))

    piece = board.piece_at(selected_square)
    color = piece.color if piece is not None else board.turn

    while True:
        draw_board()
        draw_pieces()

        overlay = pygame.Surface((BOARD_SIZE, BOARD_SIZE), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        screen.blit(overlay, (0, 0))

        for rect, piece_type in option_rects:
            pygame.draw.rect(screen, LIGHT_SQUARE, rect)
            pygame.draw.rect(screen, (30, 30, 30), rect, 3)

            preview_piece = chess.Piece(piece_type, color)
            draw_piece(preview_piece, rect.center, label=PROMOTION_LABELS[piece_type])

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                raise SystemExit
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, piece_type in option_rects:
                    if rect.collidepoint(event.pos):
                        return piece_type
                return None


def get_game_over_message(board):
    if board.is_checkmate():
        winner = "Black" if board.turn == chess.WHITE else "White"
        return f"Checkmate! {winner} wins."
    if board.is_stalemate():
        return "Stalemate! Draw."
    if board.is_insufficient_material():
        return "Draw by insufficient material."
    if board.can_claim_draw():
        return "Draw available / Draw."
    return None


pygame.init()
pygame.font.init()

screen = pygame.display.set_mode((BOARD_SIZE, BOARD_SIZE))
pygame.display.set_caption("My chess game")
PIECE_FONT = pygame.font.SysFont("arial", 48, bold=True)

selected_square = None
running = True
while running:
    draw_board()
    draw_pieces()
    game_over_text = get_game_over_message(board)
    if game_over_text:
        overlay = pygame.Surface((BOARD_SIZE, BOARD_SIZE), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        banner_font = pygame.font.SysFont("arial", 36, bold=True)
        text_surface = banner_font.render(game_over_text, True, (255, 255, 255))
        text_rect = text_surface.get_rect(center=(BOARD_SIZE // 2, BOARD_SIZE // 2))
        screen.blit(text_surface, text_rect)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            board.reset()
            selected_square = None

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if board.is_game_over():
                continue

            clicked_square = pixel_to_square(event.pos)
            if clicked_square is None:
                continue

            if selected_square is None:
                piece = board.piece_at(clicked_square)
                if piece is not None and piece.color == board.turn:
                    selected_square = clicked_square
            else:
                move = chess.Move(selected_square, clicked_square)
                promo_move = chess.Move(selected_square, clicked_square, promotion=chess.QUEEN)

                if validate_move(move):
                    board.push(move)
                elif validate_move(promo_move):
                    chosen = promotion(selected_square, clicked_square)
                    if chosen is not None:
                        final_promo = chess.Move(
                            selected_square, clicked_square, promotion=chosen
                        )
                        if validate_move(final_promo):
                            board.push(final_promo)

                selected_square = None

    pygame.display.flip()

pygame.quit()