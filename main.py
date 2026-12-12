"""게임 실행 진입점: python main.py [--input hand|mouse] [--max-frames N]"""

import argparse
import sys

from finger_slash_game.game import HEIGHT, WIDTH, run
from finger_slash_game.input_manager import CameraLostError, HandInput


def main(argv=None):
    """명령행 옵션을 읽고 게임 루프를 실행한다."""
    parser = argparse.ArgumentParser(description="FingerSlash 실행")
    parser.add_argument(
        "--max-frames", type=int, default=None,
        help="N 프레임 뒤 자동 종료 (CI·테스트용)",
    )
    parser.add_argument(
        "--input", choices=("hand", "mouse"), default="hand",
        help="hand: 웹캠 검지 끝으로 조작(기본값), mouse: 왼쪽 마우스 버튼으로 조작",
    )
    args = parser.parse_args(argv)
    if args.input == "mouse":
        run(max_frames=args.max_frames, mouse_input=True)
        return 0
    # 손 입력일 때만 불러와 마우스 실행·테스트는 MediaPipe 로딩을 기다리지 않는다
    from fruit_ninja import HandDetector, WebcamStream

    stream = WebcamStream()
    try:
        stream.start()
    except RuntimeError as error:  # 카메라를 열 수 없을 때
        print(f"웹캠을 열 수 없습니다: {error}\n마우스로 하려면 --input mouse로 실행하세요.", file=sys.stderr)
        return 1
    with stream, HandDetector(mode="video") as detector:
        try:
            run(max_frames=args.max_frames, position_input=HandInput(stream, detector, WIDTH, HEIGHT))
        except CameraLostError as error:  # run이 창을 닫은 뒤 안내하고 끝낸다
            print(f"{error}. 웹캠 연결을 확인하세요.", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
