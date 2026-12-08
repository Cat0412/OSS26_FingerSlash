"""게임 실행 진입점: python main.py [--max-frames N]"""

import argparse

from finger_slash_game.game import run


def main(argv=None):
    parser = argparse.ArgumentParser(description="FingerSlash 실행")
    parser.add_argument(
        "--max-frames", type=int, default=None,
        help="N 프레임 뒤 자동 종료 (CI·테스트용)",
    )
    args = parser.parse_args(argv)
    run(max_frames=args.max_frames)


if __name__ == "__main__":
    main()
