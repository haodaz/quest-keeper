"""Where Quest Keeper's game lives. The game is Life RPG: the same brain that answers its iMessage line."""

LIFE_RPG_URL = "https://life-rpg-gilt-ten.vercel.app"
LIFE_RPG_API = LIFE_RPG_URL + "/api/brain"

# Judges expect an answer in under 20 s; the game usually answers in 0.1-2 s.
API_TIMEOUT_SECONDS = 12
REPLY_DEADLINE_SECONDS = 14
