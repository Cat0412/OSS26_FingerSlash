"""게임 실행 진입점: python main.py [--input mouse] [--max-frames N]"""

import argparse

from finger_slash_game.game import run


def main(argv=None):
    """명령행 옵션을 읽고 게임 루프를 실행한다."""
    parser = argparse.ArgumentParser(description="FingerSlash 실행")
    parser.add_argument(
        "--max-frames", type=int, default=None,
        help="N 프레임 뒤 자동 종료 (CI·테스트용)",
    )
    parser.add_argument(
        "--input", choices=("mouse",), help="왼쪽 마우스 버튼으로 조작",
    )
    args = parser.parse_args(argv)
    run(max_frames=args.max_frames, mouse_input=args.input == "mouse")


if __name__ == "__main__":
    main()
