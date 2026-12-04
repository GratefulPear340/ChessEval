import os
import platform
import chess
import chess.engine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STOCKFISH_NAME = (
    "stockfish.exe" if platform.system() == "Windows" else "stockfish"
)
STOCKFISH_PATH = os.path.join(BASE_DIR, STOCKFISH_NAME)

PIECE_VALUES = {
    chess.PAWN: 1,
    chess.KNIGHT: 3,
    chess.BISHOP: 3,
    chess.ROOK: 5,
    chess.QUEEN: 9,
    chess.KING: 0,
}


def get_material_balance(board, color):
  return sum(
      len(board.pieces(pt, color)) * val for pt, val in PIECE_VALUES.items()
  )


def get_best_move_advice(board, engine, user_color, depth=15):
  info = engine.analyse(board, chess.engine.Limit(depth=depth))
  best_move = info["pv"][0]
  best_move_san = board.san(best_move)
  score = info["score"].pov(user_color).score(mate_score=10000)

  mat_before = get_material_balance(board, user_color) - get_material_balance(
      board, not user_color
  )
  temp_board = board.copy()
  temp_board.push(best_move)

  is_brilliant = False
  if not temp_board.is_game_over():
    opp_info = engine.analyse(temp_board, chess.engine.Limit(depth=depth - 2))
    if "pv" in opp_info and len(opp_info["pv"]) > 0:
      opp_reply = opp_info["pv"][0]
      if temp_board.is_capture(opp_reply):
        temp_board.push(opp_reply)
        mat_after = get_material_balance(
            temp_board, user_color
        ) - get_material_balance(temp_board, not user_color)
        if mat_after < mat_before and score >= 150:
          is_brilliant = True

  tag = "BRILLIANT (!!)" if is_brilliant else "BEST MOVE (*)"

  if abs(score) >= 9000:
    mate_in = (10000 - abs(score) + 1) // 2
    eval_str = f"Mate in {mate_in}" if score > 0 else f"Opponent Mate in {mate_in}"
  else:
    eval_str = f"{score / 100:+.2f}"

  return best_move, best_move_san, tag, eval_str


def run_assistant():
  if not os.path.exists(STOCKFISH_PATH):
    print(f"ERROR: Could not find '{STOCKFISH_NAME}' in {BASE_DIR}")
    return

  board = chess.Board()

  while True:
    choice = input("Are you playing as White or Black? (w/b): ").strip().lower()
    if choice in ["w", "white"]:
      user_color = chess.WHITE
      break
    elif choice in ["b", "black"]:
      user_color = chess.BLACK
      break
    print("Please type 'w' or 'b' and press Enter.")

  print(
      "\nStarting assistant... Type 'undo' to reverse a move, or 'quit' to"
      " exit.\n"
  )

  with chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH) as engine:
    while not board.is_game_over():
      print("-" * 40)
      print(board)
      print("-" * 40)

      if board.turn == user_color:
        best_move, move_san, tag, eval_str = get_best_move_advice(
            board, engine, user_color
        )
        print(f"\n>>> YOUR TURN ({'White' if user_color else 'Black'})")
        print(f">>> Recommended: {move_san}  [{tag}]  (Eval: {eval_str})")

        played = input(
            f"Press Enter to play '{move_san}', type your move, or 'undo': "
        ).strip()
        if played.lower() == "quit":
          break
        elif played.lower() == "undo":
          if len(board.move_stack) > 0:
            undone = board.pop()
            print(f"Undid move: {undone}")
          else:
            print("Nothing to undo—you are at the start of the game!")
          continue
        elif played == "":
          board.push(best_move)
        else:
          try:
            board.push(board.parse_san(played))
          except ValueError:
            print("Invalid or illegal move! Try again.")
            continue
      else:
        opp_name = "Black" if user_color == chess.WHITE else "White"
        opp_input = input(
            f"\nEnter {opp_name}'s move (or 'undo' to go back): "
        ).strip()

        if opp_input.lower() == "quit":
          break
        elif opp_input.lower() == "undo":
          if len(board.move_stack) > 0:
            undone = board.pop()
            print(f"Undid move: {undone}")
          else:
            print("Nothing to undo!😂😂")
          continue

        try:
          move = board.parse_san(opp_input)
          board.push(move)
        except ValueError:
          print(
              "Invalid move notation.💀"*2

          )

  if board.is_game_over():
    print("\nGame Over! Result:", board.result())


if __name__ == "__main__":
  run_assistant()
