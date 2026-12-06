"""Manage screen transitions independently of drawing and input hardware."""

from collections.abc import Callable
from enum import Enum
from typing import Generic, Protocol, TypeVar


class Screen(Enum):
    """Identify the screen the game should display."""

    START = "start"
    PLAYING = "playing"
    GAME_OVER = "game_over"


class GameState(Protocol):
    """Expose the fields needed from the game rules."""

    @property
    def score(self) -> int:
        """Return the current score."""
        ...

    @property
    def game_over(self) -> bool:
        """Return whether play has ended."""
        ...


State = TypeVar("State", bound=GameState)


class ScreenFlow(Generic[State]):
    """Own the active screen, game state, and high-score display values."""

    def __init__(
        self,
        new_game: Callable[[], State],
        load_high_score: Callable[[str], int],
        save_high_score: Callable[[int, str], bool],
        score_path: str = "highscore.json",
    ) -> None:
        """Read the high score and retain the game factory and score callbacks."""
        self.screen = Screen.START
        self.game: State | None = None
        self.high_score = load_high_score(score_path)
        self.new_record = False
        self._new_game = new_game
        self._save_high_score = save_high_score
        self._score_path = score_path

    def update(self, button_activated: bool = False) -> None:
        """Advance the screen using the active button's one-shot activation."""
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
