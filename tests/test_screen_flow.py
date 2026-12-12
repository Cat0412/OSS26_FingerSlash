"""실제 버튼 입력과 임시 점수 저장소로 화면 전환을 테스트한다."""

import json
from dataclasses import dataclass
from pathlib import Path
from unittest.mock import Mock

import pytest

from finger_slash_game.hover_button import HoverButton
from finger_slash_game.screen_flow import Screen, ScreenFlow


@dataclass
class Game:
    """화면 전환 테스트에 사용할 변경 가능한 가짜 게임 상태를 제공한다."""

    score: int = 0
    lives: int = 3
    game_over: bool = False


def test_starts_after_one_second_hover():
    """실제 체류 버튼으로 1초가 됐을 때만 게임이 만들어지는지 확인한다."""
    new_game = Mock(side_effect=Game)
    flow = ScreenFlow(new_game, lambda _: 10, Mock())
    assert flow.high_score == 10
    button = HoverButton((10, 20, 100, 40))
    for now in (0.0, 0.9):
        flow.update(button.update((50, 40), now))
        assert flow.screen is Screen.START
    new_game.assert_not_called()
    flow.update(button.update((50, 40), 1.0))
    assert flow.screen is Screen.PLAYING
    new_game.assert_called_once_with()


@pytest.mark.parametrize("score", [15, 5, 10])
def test_game_over_updates_score_once(tmp_path, score):
    """더 높은 점수만 JSON으로 저장하고 기존 파일 내용이 보존되는지 확인한다."""
    path = tmp_path / "highscore.json"
    original = '{"score":10,"date":"2026-12-06"}'
    path.write_text(original, encoding="utf-8")

    def save_score(value, filename):
        """JSON 파일 형식으로 공개 점수 API의 동작을 흉내 낸다."""
        destination = Path(filename)
        if value <= json.loads(destination.read_text(encoding="utf-8"))["score"]:
            return False
        destination.write_text(json.dumps({"score": value, "date": "2026-12-07"}), encoding="utf-8")
        return True

    save = Mock(side_effect=save_score)
    flow = ScreenFlow(Game, lambda _: 10, save, str(path))
    flow.update(button_activated=True)
    flow.game.score, flow.game.game_over = score, True
    for _ in range(2):
        flow.update()
    assert flow.screen is Screen.GAME_OVER
    assert flow.new_record is (score > 10)
    assert flow.high_score == max(10, score)
    stored = path.read_text(encoding="utf-8")
    expected = json.dumps({"score": score, "date": "2026-12-07"}) if score > 10 else original
    assert stored == expected
    save.assert_called_once_with(score, str(path))


def test_restart_replaces_game_once():
    """재시작 상태를 한 번만 만들고 플레이 중 반복 발동은 무시하는지 확인한다."""
    previous = Game(score=15, lives=0)
    restarted = Game()
    new_game = Mock(side_effect=[previous, restarted])
    flow = ScreenFlow(new_game, lambda _: 0, Mock(return_value=True))
    flow.update(button_activated=True)
    previous.game_over = True
    flow.update()
    new_game.reset_mock()
    for _ in range(2):
        flow.update(button_activated=True)
    assert flow.screen is Screen.PLAYING
    assert flow.game is restarted
    assert not flow.new_record
    assert new_game.call_count == 1


def test_default_score_path_uses_user_data_dir(isolated_data_dir):
    """경로 없이 만들면 실행 폴더가 아니라 사용자 데이터 폴더의 파일을 읽는지 확인한다."""
    load = Mock(return_value=0)

    ScreenFlow(Mock(), load, Mock())

    load.assert_called_once_with(str(isolated_data_dir / "highscore.json"))
