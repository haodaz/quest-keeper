"""Live smoke test: plays a short quest against the real Life RPG API and checks the card (no uAgents needed)."""

import time
import uuid

from http_client import clean, run_quest_turn, session_for, strip_mention


def test_pure_helpers():
    assert strip_mention("@agent1qabc laundry, tax form") == "laundry, tax form"
    assert strip_mention("@quest-keeper @agent1qx  hit tax") == "hit tax"
    assert session_for("agent1qA") == session_for("agent1qA") != session_for("agent1qB")
    assert "agent1q" not in session_for("agent1qA")
    assert clean("\U0001F9FA Laundry Golem ▰▰") == "Laundry Golem"


def test_live_quest():
    sender = "agent1qtest" + uuid.uuid4().hex[:8]
    t0 = time.perf_counter()
    card = run_quest_turn("@agent1qxyz laundry, tax form, call mom", sender)
    first = time.perf_counter() - t0
    assert "### Quest Keeper" in card and "Laundry Golem" in card and "status: completed" in card
    assert "agent1q" not in card.split("`status")[0]  # the mention never reaches the game
    assert first < 15, first
    card2 = run_quest_turn("laundry done", sender)
    assert "XP" in card2 and "Laundry Golem" in card2
    print(card, "\n\n---\n\n", card2, f"\n\n(first turn {first:.1f}s)")


if __name__ == "__main__":
    test_pure_helpers()
    test_live_quest()
    print("\nOK")
