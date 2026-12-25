"""Entry point for The Caverns."""

import os

from src.core.game import Game
from src.core.test_mode import parse_cli_args

if __name__ == "__main__":
    args = parse_cli_args()
    game = Game(test_options=args if args.test else None)

    if os.environ.get("ENABLE_PROFILES", False):
        import cProfile

        cProfile.run("game.run()", filename="game.prof", sort="cumtime")
    else:
        game.run()
