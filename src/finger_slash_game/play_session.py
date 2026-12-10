"""물체 발사, 이동, 베기 판정과 게임 규칙을 연결해 한 판을 진행한다."""

from finger_slash_game.fruit_physics import Projectile, launches
from finger_slash_game.game_rules import GameRules
from finger_slash_game.slicing import detect_slice

SPAWN_INTERVAL = 1.0  # s
MIN_SLICE_SPEED = 500  # px/s


class GameSession(GameRules):
    """한 판을 진행한다. 점수·목숨·game_over는 GameRules에서 물려받고, 바깥에서는 update만 부른다."""

    def __init__(self, width: int = 1280, height: int = 720, seed: int | None = None) -> None:
        """경과 시간 0, 물체 0개인 새 게임을 만든다.

        Args:
            width: 화면 너비(px).
            height: 화면 높이(px).
            seed: 발사 순서를 재현할 난수 시드.
        Raises:
            없음.
        Examples:
            >>> GameSession().active
            []
        """
        super().__init__()
        self.height = height
        self.elapsed = 0.0
        self.active: list[Projectile] = []
        self._launcher = launches(width, height, seed)
        self._spawn_timer = 0.0

    def update(
        self,
        dt: float,
        previous: tuple[float, float] | None,
        current: tuple[float, float] | None,
    ) -> None:
        """발사·이동·베기·놓침 순서로 한 프레임을 진행한다. 게임이 끝나면 같은 프레임 안에서도 점수·목숨은 더 바뀌지 않는다.

        Args:
            dt: 지난 프레임부터 경과한 시간(초).
            previous: 지난 프레임의 입력 위치(px). 없으면 None.
            current: 이번 프레임의 입력 위치(px). 없으면 None.
        Returns:
            None.
        Raises:
            없음.
        Examples:
            >>> game = GameSession(seed=7)
            >>> game.update(SPAWN_INTERVAL, None, None)
            >>> len(game.active)
            1
        """
        if self.game_over:
            return
        self.elapsed += dt
        self._spawn_timer += dt
        # 1/30을 30번 더하면 1.0보다 살짝 작아지므로 오차를 허용해 제때 발사
        while self._spawn_timer >= SPAWN_INTERVAL - 1e-9:
            self.active.append(next(self._launcher))
            self._spawn_timer -= SPAWN_INTERVAL

        for obj in self.active:
            obj.update(dt)

        # 프레임 이동 거리 기준이라 최소 속도에 dt를 곱해야 프레임률과 무관해짐
        if previous is not None and current is not None:
            min_speed = MIN_SLICE_SPEED * dt
            for obj in list(self.active):
                center = (obj.x, obj.y)
                if detect_slice(previous, current, center, obj.radius, min_speed):
                    obj.slice(self.active)
                    self.apply(obj.kind, sliced=True, now=self.elapsed)

        for obj in [obj for obj in self.active if obj.has_fallen(self.height)]:
            self.active.remove(obj)
            self.apply(obj.kind, sliced=False, now=self.elapsed)
