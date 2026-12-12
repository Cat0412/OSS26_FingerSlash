"""화면 그리기와 입력 장치에서 분리해 화면 전환을 관리한다."""

from collections.abc import Callable
from enum import Enum
from typing import Generic, Protocol, TypeVar

from finger_slash_game.high_score import default_score_path


class Screen(Enum):
    """게임이 표시할 화면을 구분한다."""

    START = "start"
    PLAYING = "playing"
    GAME_OVER = "game_over"


class GameState(Protocol):
    """게임 규칙에서 화면 전환에 필요한 필드를 제공한다."""

    @property
    def score(self) -> int:
        """현재 점수를 반환한다."""
        ...

    @property
    def game_over(self) -> bool:
        """게임이 끝났는지 반환한다."""
        ...


State = TypeVar("State", bound=GameState)


class ScreenFlow(Generic[State]):
    """현재 화면과 게임 상태, 표시할 최고 점수를 관리한다."""

    def __init__(
        self,
        new_game: Callable[[], State],
        load_high_score: Callable[[str], int],
        save_high_score: Callable[[int, str], bool],
        score_path: str | None = None,
    ) -> None:
        """최고 점수를 읽고 게임 생성 함수와 점수 처리 함수를 보관한다.

        Args:
            new_game: 새 게임 상태를 만드는 함수.
            load_high_score: 경로를 받아 저장된 최고 점수를 돌려주는 함수.
            save_high_score: 점수와 경로를 받아 새 기록 저장 여부를 돌려주는 함수.
            score_path: 최고 점수 파일 경로. None이면 사용자 데이터 폴더
                (high_score.default_score_path)를 쓴다.
        """
        # 경로 없이 만들어도 실행한 폴더에 highscore.json이 생기지 않도록 사용자 데이터 폴더로 보낸다.
        if score_path is None:
            score_path = default_score_path()
        self.screen = Screen.START
        self.game: State | None = None
        self.high_score = load_high_score(score_path)
        self.new_record = False
        self._new_game = new_game
        self._save_high_score = save_high_score
        self._score_path = score_path

    def update(self, button_activated: bool = False) -> None:
        """현재 버튼의 한 번만 발생하는 발동 신호에 따라 화면을 전환한다."""
        if self.screen is Screen.PLAYING:
            if self.game is not None and self.game.game_over:
                score = self.game.score
                self.new_record = self._save_high_score(score, self._score_path)
                if self.new_record:
                    self.high_score = score
                self.screen = Screen.GAME_OVER
        elif button_activated:
            self.game = self._new_game()
            self.new_record = False
            self.screen = Screen.PLAYING
