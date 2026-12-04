from mlgame.utils.enum import get_ai_name

from ..src.env import INVINCIBLE_TIME, PARALYSIS_TIME
from ..src.game import SwimmingSquidBattle

IDLE_STATUS = {
    "paralysis": 0,
    "invincible": 0,
}


def test_scene_info_status_is_idle_before_collision():
    game = SwimmingSquidBattle()
    data = game.get_data_from_game_to_player()

    assert data[get_ai_name(0)]["self_status"] == IDLE_STATUS
    assert data[get_ai_name(0)]["opponent_status"] == IDLE_STATUS
    assert data[get_ai_name(1)]["self_status"] == IDLE_STATUS
    assert data[get_ai_name(1)]["opponent_status"] == IDLE_STATUS


def test_loser_is_paralyzed_and_both_are_invincible():
    game = SwimmingSquidBattle()
    game.squid1.collision_between_squids(-3, [])
    game.squid2.collision_between_squids(3, [])

    data = game.get_data_from_game_to_player()

    assert data[get_ai_name(0)]["self_status"] == {
        "paralysis": PARALYSIS_TIME,
        "invincible": INVINCIBLE_TIME,
    }
    assert data[get_ai_name(0)]["opponent_status"] == {
        "paralysis": 0,
        "invincible": INVINCIBLE_TIME,
    }
    assert data[get_ai_name(1)]["self_status"]["paralysis"] == 0
    assert data[get_ai_name(1)]["opponent_status"]["paralysis"] == PARALYSIS_TIME


def test_paralysis_ends_while_invincible_remains():
    game = SwimmingSquidBattle()
    game.squid1.collision_between_squids(-3, [])
    assert game.squid1.ai_status()["paralysis"] == PARALYSIS_TIME

    for _ in range(PARALYSIS_TIME - 1):
        game.squid1.update(0, "NONE")
    last_paralysis_frame = game.squid1.ai_status()
    assert last_paralysis_frame["paralysis"] == 1
    assert last_paralysis_frame["invincible"] == INVINCIBLE_TIME - PARALYSIS_TIME + 1

    game.squid1.update(0, "NONE")
    after_paralysis = game.squid1.ai_status()
    assert after_paralysis["paralysis"] == 0
    assert after_paralysis["invincible"] == INVINCIBLE_TIME - PARALYSIS_TIME


def test_invincible_squid_reports_remaining_frames():
    game = SwimmingSquidBattle()
    game.squid1._invincible_left = INVINCIBLE_TIME

    status = game.get_data_from_game_to_player()[get_ai_name(0)]["self_status"]
    assert status == {
        "paralysis": 0,
        "invincible": INVINCIBLE_TIME,
    }


def test_invincible_squids_do_not_take_damage_when_overlapping():
    game = SwimmingSquidBattle()
    game.squid1.rect.center = game.squid2.rect.center
    game.squid1._lv = 2
    game.squid2._lv = 1
    game.squid1._invincible_left = 1000
    game.squid2._invincible_left = 1000
    game.squid1.update(0, "NONE")
    game.squid2.update(0, "NONE")

    game._check_squids_collision()

    assert game.squid1.score == 0
    assert game.squid2.score == 0
    assert game.squid2.ai_status()["paralysis"] == 0


def test_overlap_applies_paralysis_only_to_the_lower_level():
    game = SwimmingSquidBattle()
    game.squid1.rect.center = game.squid2.rect.center
    game.squid1._lv = 2
    game.squid2._lv = 1
    game.squid1._score = 40
    game.squid2._score = 10
    game.frame_count = 10

    game._check_squids_collision()

    assert game.squid1.score == 43
    assert game.squid2.score == 7
    assert game.squid1.ai_status() == {"paralysis": 0, "invincible": INVINCIBLE_TIME}
    assert game.squid2.ai_status() == {
        "paralysis": PARALYSIS_TIME,
        "invincible": INVINCIBLE_TIME,
    }
