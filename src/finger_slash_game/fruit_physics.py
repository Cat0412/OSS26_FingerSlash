"""화면 아래가 +y인 픽셀 좌표계에서 과일과 폭탄을 이동시킨다."""

from dataclasses import dataclass
from random import Random

GRAVITY = 1000  # px/s²
RADIUS = 20  # px

@dataclass(eq=False)
class Projectile:
    """활성 목록에서 개별 물체를 식별한다. 속도 단위는 px/s이다."""

    x: float
    y: float
    vx: float
    vy: float
    kind: str
    radius: float = RADIUS
    sliced: bool = False

    def update(self, dt: float) -> None:
        """초기 속도와 중력 1000 px/s²로 위치와 속도를 갱신한다.

        Args:
            dt: 경과 시간(초).
        Returns:
            None.
        Raises:
            없음.
        Examples:
            >>> obj = Projectile(100, 700, 50, -600, "fruit")
            >>> obj.update(0.5)
            >>> obj.y
            525.0
        """
        self.x += self.vx * dt
        self.y += self.vy * dt + 0.5 * GRAVITY * dt**2
        self.vy += GRAVITY * dt

    def has_fallen(self, height: float) -> bool:
        """베이지 않은 물체가 하강하며 화면을 완전히 벗어났는지 판정한다.

        Args:
            height: 화면 높이(px).
        Returns:
            물체 윗부분까지 화면 아래이면 하강 중에만 True.
        Raises:
            없음.
        Examples:
            >>> Projectile(10, 741, 0, 1, "fruit").has_fallen(720)
            True
        """
        return not self.sliced and self.vy > 0 and self.y - self.radius > height

    def slice(self, active: list["Projectile"]) -> bool:
        """처음 베인 물체를 활성 목록에서 제거한다.

        Args:
            active: 각 활성 물체를 한 번씩 담은 목록.
        Returns:
            이번 호출에서 베었으면 True.
        Raises:
            ValueError: 처음 베려는 물체가 목록에 없는 경우.
        Examples:
            >>> obj = Projectile(10, 20, 0, 1, "bomb")
            >>> obj.slice([obj])
            True
        """
        if self.sliced:
            return False
        active.remove(self)
        self.sliced = True
        return True


def launches(width: int, height: int, seed: int | None = None):
    """호출자가 물체를 요청할 때마다 화면 바로 아래에서 발사한다.

    Args:
        width: 화면 너비(px).
        height: 화면 높이(px).
        seed: 발사 순서를 재현할 난수 시드.
    Yields:
        무작위 수평 위치와 초기 속도를 가진 과일 또는 폭탄.
    Raises:
        없음.
    Examples:
        >>> next(launches(1280, 720, seed=7)).vy < 0
        True
    """
    rng = Random(seed)
    while True:
        yield Projectile(
            x=rng.uniform(0, width),
            y=height + RADIUS,
            vx=rng.uniform(-180, 180),
            vy=rng.uniform(-750, -500),
            kind=rng.choice(("fruit", "bomb")),
        )
