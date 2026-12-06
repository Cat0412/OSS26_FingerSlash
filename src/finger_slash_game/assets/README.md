# 게임 에셋 (Game assets)

게임이 쓰는 이미지 파일을 모아 두는 곳이다. 패키지 안에 있어서
`pip install` 하면 함께 설치된다.

## 파일 목록

| 파일 | 내용 | 크기 | 출처 | 라이선스 | 상태 |
|---|---|---|---|---|---|
| images/fruits/watermelon.png | 수박 | 128×128, 투명 배경 | placeholder_art.py로 생성 | MIT (레포 라이선스) | placeholder |
| images/fruits/orange.png | 오렌지 | 128×128, 투명 배경 | placeholder_art.py로 생성 | MIT (레포 라이선스) | placeholder |
| images/fruits/apple.png | 사과 | 128×128, 투명 배경 | placeholder_art.py로 생성 | MIT (레포 라이선스) | placeholder |
| images/bombs/bomb.png | 폭탄 | 128×128, 투명 배경 | placeholder_art.py로 생성 | MIT (레포 라이선스) | placeholder |
| images/backgrounds/board.png | 나무 판자 배경 | 800×600 (게임 창 크기), 불투명 | placeholder_art.py로 생성 | MIT (레포 라이선스) | placeholder |

placeholder 파일은 팀원이 코드로 직접 그린 임시 그림이라 레포의
MIT 라이선스를 따른다. 최종 아트(#12)가 나오면 **같은 경로, 같은
파일 이름**으로 교체하고 이 표의 출처·라이선스·상태를 고친다.

## 규칙

- 폴더: `images/<종류>/` (fruits, bombs, backgrounds)
- 파일 이름: 소문자 snake_case, 코드의 이름과 같게 (예: `watermelon`)
- 과일·폭탄: 투명 배경 PNG, 128×128
- 배경: 불투명 PNG, 게임 창 크기 (`game.py`의 WIDTH×HEIGHT)
- 외부 파일은 출처와 라이선스를 확인하고 이 표에 적은 뒤 추가한다.

## placeholder 다시 만들기

    python tools/generate_placeholders.py          # 없는 파일만 생성
    python tools/generate_placeholders.py --force  # 모두 덮어쓰기

`--force`는 최종 아트도 덮어쓰므로 주의한다.

## 나중에 추가할 것

- `sounds/` (효과음·배경음), `fonts/` (글꼴): 필요할 때 폴더를 만든다.
