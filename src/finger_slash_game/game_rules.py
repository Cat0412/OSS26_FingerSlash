"""점수, 콤보와 목숨을 관리하는 게임 규칙."""

from collections import deque
from dataclasses import dataclass, field
from typing import Literal


@dataclass
class GameRules:
    """새 게임은 0점, 목숨 3개로 시작한다.

    1초 이내(양 끝 포함)에 과일 3개를 베면 보너스 2점을 얻는다.
    보너스를 받은 과일은 다음 콤보에서 제외한다.
    """

    score: int = field(default=0, init=False)
    lives: int = field(default=3, init=False)
    _fruit_times: deque[float] = field(default_factory=deque, init=False, repr=False)

    @property
    def game_over(self) -> bool:
        """목숨이 모두 소진됐는지 반환한다.

        Returns:
            남은 목숨이 0이면 True.
        Examples:
            >>> GameRules().game_over
            False
        """
        return self.lives == 0

    def apply(self, kind: Literal["fruit", "bomb"], *, sliced: bool, now: float) -> None:
        """물체 하나의 베기 또는 놓침 결과를 반영한다. 게임 종료 후에는 무시한다.

        Args:
            kind: 과일("fruit") 또는 폭탄("bomb").
            sliced: 베었으면 True, 놓쳤으면 False.
            now: 게임 시작 후 경과 시간(초). 사건 순서대로 전달한다.
        Returns:
            None.
        Raises:
            ValueError: 게임 중 지원하지 않는 물체 종류를 전달한 경우.
        Examples:
            >>> game = GameRules()
            >>> game.apply("fruit", sliced=True, now=0.5)
            >>> game.score
            1
        """
        if self.game_over:
            return
        if kind not in ("fruit", "bomb"):
            raise ValueError(f"지원하지 않는 물체 종류: {kind}")
        if kind == "bomb":
            if sliced:
                self.lives -= 1
            return
        if not sliced:
            self.lives -= 1
            return

        self.score += 1
        while self._fruit_times and now - self._fruit_times[0] > 1.0:
            self._fruit_times.popleft()
        self._fruit_times.append(now)
        if len(self._fruit_times) == 3:
            self.score += 2
            self._fruit_times.clear()
