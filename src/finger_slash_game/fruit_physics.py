"""화면 아래가 +y인 픽셀 좌표계에서 과일과 폭탄을 이동시킨다."""

from dataclasses import dataclass
from random import Random

GRAVITY = 1000  # px/s²
RADIUS = 40  # px, 폭탄과 종류를 정하지 않은 물체의 반지름
FRUIT_RADII = {"apple": 40, "orange": 50, "watermelon": 60}  # px, 과일 종류별 반지름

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
    fruit: str | None = None  # 과일 종류(FRUIT_RADII의 키). 폭탄이면 None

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
            >>> Projectile(10, 761, 0, 1, "fruit").has_fallen(720)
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


def launch(
    rng: Random, width: int, height: int, speed: float = 1.0, bomb_chance: float = 0.5
) -> Projectile:
    """화면 바로 아래에서 물체 하나를 무작위 위치와 초기 속도로 발사한다.

    Args:
        rng: 위치, 속도, 종류를 뽑을 난수 생성기.
        width: 화면 너비(px).
        height: 화면 높이(px).
        speed: vx, vy에 곱할 속도 배율.
        bomb_chance: 폭탄이 나올 확률(0~1).
    Returns:
        과일 또는 폭탄 Projectile.
    Raises:
        ValueError: speed가 0 이하이거나 bomb_chance가 0~1 밖인 경우.
    Examples:
        >>> launch(Random(7), 1280, 720, bomb_chance=0).kind
        'fruit'
    """
    if not (speed > 0 and 0 <= bomb_chance <= 1):
        raise ValueError(f"need speed > 0 and 0 <= bomb_chance <= 1, got {speed=}, {bomb_chance=}")
    x = rng.uniform(0, width)
    vx = rng.uniform(-180, 180) * speed
    vy = rng.uniform(-750, -500) * speed
    if rng.random() < bomb_chance:
        return Projectile(x, height + RADIUS, vx, vy, "bomb")
    fruit = rng.choice(sorted(FRUIT_RADII))
    radius = FRUIT_RADII[fruit]
    return Projectile(x, height + radius, vx, vy, "fruit", radius, fruit=fruit)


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
        yield launch(rng, width, height)
