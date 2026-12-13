"""
Quest Keeper's job, without any uAgents code (so it can be tested on its own):
take what someone typed in ASI:One, play it as a turn of Life RPG for that person, and turn the result into a
short, readable quest card in Markdown.
"""


import hashlib
import json
import re
import time
import urllib.request

from config import API_TIMEOUT_SECONDS, LIFE_RPG_API, LIFE_RPG_URL

# Emoji and decorative symbols are dropped: the card reads like the game's own parchment, not a chat sticker sheet.
_EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⌀-⏿⬀-⯿️‍■-◿]")
_MENTION = re.compile(r"^\s*(?:@\S+\s*)+")


def strip_mention(text: str) -> str:
    """ASI:One may put '@agent1q... ' or '@quest-keeper ' in front of the message; the game must not see it."""
    return _MENTION.sub("", text or "").strip()


def session_for(sender: str) -> str:
    """One save per ASI:One user, keyed by a hash of their agent address (the address itself never leaves)."""
    return "asi-" + hashlib.sha256(("quest-keeper:" + sender).encode("utf-8")).hexdigest()[:24]


def clean(text: str) -> str:
    text = _EMOJI.sub("", text or "")
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    return text.strip()


def call_life_rpg(message: str, session: str) -> dict:
    """POST one message to the live Life RPG brain. Raises on network errors or a bad status."""
    body = json.dumps({"message": message[:500], "session": session}).encode("utf-8")
    req = urllib.request.Request(LIFE_RPG_API, data=body, headers={"Content-Type": "application/json", "User-Agent": "quest-keeper/1.0"}, method="POST")
    with urllib.request.urlopen(req, timeout=API_TIMEOUT_SECONDS) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _md_lines(text: str) -> str:
    """Single line breaks survive Markdown as hard breaks; headings in capitals become bold."""
    out = []
    for line in clean(text).split("\n"):
        stripped = line.strip()
        if stripped and stripped.isupper() and len(stripped) <= 40 and not any(c.isdigit() for c in stripped) and any(c.isalpha() for c in stripped):
            out.append(f"**{stripped.title()}**")
        else:
            out.append(line)
    return "  \n".join(out)


def render(data: dict, latency_ms: int) -> str:
    """The quest card: what the game said, the hero, the board, what to type next, and a trace line."""
    turn = (data.get("turns") or [{}])[0]
    replies = [r.get("text", "") for r in turn.get("replies", []) if r.get("text")]
    hero = data.get("hero") or {}
    board = hero.get("board") or []

    parts = ["### Quest Keeper", ""]
    parts.append("\n\n".join(_md_lines(t) for t in replies) or "The quest board is quiet. Send your to-dos, commas between.")
    if hero:
        parts += ["", f"**Hero** Lv {hero.get('level', 1)} {hero.get('title', 'Wanderer')} · {hero.get('xp', 0)} XP · streak {hero.get('streak', 0)} · slain {hero.get('slain', 0)}  "]
    if board:
        parts += [f"**On the board:** {', '.join(board[:8])}"]
    parts += [
        "",
        "**Next:** reply `<task> done` (like `laundry done`) to strike a monster, `hit <task>` to cut one head off a big one, `plan` for today's order, or send more to-dos.",
        f"Keep the quest going by text on iMessage: {LIFE_RPG_URL}",
        "",
    ]
    brain = f"Life RPG + {turn['modelName']} on {turn.get('provider', 'Nebius')}" if turn.get("model") and turn.get("modelName") else "Life RPG rules engine"
    parts.append(f"`status: completed | brain: {brain} | latency: {latency_ms} ms`")
    return "\n".join(parts)


def run_quest_turn(raw_text: str, sender: str) -> str:
    """The whole job, synchronously: used by the agent (in a thread) and by the tests."""
    text = strip_mention(raw_text)
    if not text:
        return ""
    started = time.perf_counter()
    data = call_life_rpg(text, session_for(sender))
    return render(data, int((time.perf_counter() - started) * 1000))


def fallback(reason: str, latency_ms: int) -> str:
    return "\n".join([
        "### Quest Keeper",
        "",
        "The quest board did not answer in time, so I stopped instead of leaving you waiting. Send the same message again in a moment.",
        f"You can also play directly: {LIFE_RPG_URL}",
        "",
        f"`status: {reason} | latency: {latency_ms} ms`",
    ])
