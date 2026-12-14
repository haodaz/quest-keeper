# Quest Keeper

**Hire it in ASI:One:** https://asi1.ai/ai/quest-keeper
(agent address: `agent1qdl036vwd2rl6k2zzqw46jphum59cpzuznlh76mtcpjqg0d0ytgh6hwp4z9`)

**Try it without a login:** https://life-rpg-gilt-ten.vercel.app/quest-keeper (same job, same live game)

Quest Keeper turns your to-do list into an RPG quest board, and keeps score while you actually do the things.

- Send `laundry, tax form, call mom`: three monsters appear, each with a level; the biggest one is split into three first steps.
- Your very first message counts: open with a list or a worry and you get the welcome and the answer together.
- Send `laundry done`: you strike it, gain XP and gold, and the board updates.
- `hit tax` cuts one head off a big monster (one step done), `plan` orders your day, `status` shows your hero.
- Tell it what is weighing on you (`talk I'm stuck`, or just say it): the Keeper answers kindly with one tiny step, and sharing it makes your hero stronger (WIS +1, +10 XP, once a day). A message that sounds like a crisis gets a fixed, careful reply pointing to real people.

Each reply is a short quest card plus a trace line: which brain answered and how long it took.

## The job behind it (a real, stateful tool call)

Quest Keeper is a thin specialist in front of a live game. Every message is played as a turn of
[Life RPG](https://life-rpg-gilt-ten.vercel.app) through its public API (`POST /api/brain`), the same brain that
answers Life RPG's iMessage line. The game keeps each person's save (monsters, XP, streak), so the next message
continues the same quest. Messy messages go through an open model, Qwen3-30B-A3B on Nebius Token Factory; clear ones
are answered by the rules engine in well under a second.

- Your ASI:One address is never sent anywhere: the game sees only a SHA-256 hash of it (`session_for`).
- Every message is acknowledged at once; the turn runs under a 14 s deadline and falls back with an honest note
  instead of hanging.
- Merry Shipmas usage telemetry sends only an HMAC-SHA256 hash (`telemetry.py`), and only once its keys are set.

## Files

| File | What it does |
|---|---|
| `agent.py` | The uAgent (hosted on Agentverse, or self-run with `AGENT_SEED`) |
| `protocols.py` | Agent Chat Protocol: acknowledge, count, play the turn under a deadline, reply |
| `http_client.py` | The job itself, no uAgents code: strip the @mention, call Life RPG, render the card |
| `config.py` | Life RPG endpoint and time limits |
| `telemetry.py` | Hashed Merry Shipmas usage ping |
| `test_quest.py` | Live smoke test against the real game (`python3 test_quest.py`) |

Built for Merry Shipmas 2026, Fetch.ai "Get your agent hired".
