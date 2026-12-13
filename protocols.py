"""
Agent Chat Protocol for Quest Keeper.

Every message: acknowledge at once, count the user for Merry Shipmas (hashed, non-blocking), play the text as a
Life RPG turn for that user under a hard deadline, and reply with a quest card.
"""

import asyncio
import time
from datetime import datetime, timezone
from uuid import uuid4

from uagents import Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    TextContent,
    chat_protocol_spec,
)

from config import REPLY_DEADLINE_SECONDS
from http_client import fallback, run_quest_turn
from telemetry import track_shipmas_user

protocol = Protocol(spec=chat_protocol_spec)


@protocol.on_message(ChatMessage)
async def handle_message(ctx: Context, sender: str, msg: ChatMessage):
    # 1. Acknowledge immediately so ASI:One shows the agent is alive.
    await ctx.send(sender, ChatAcknowledgement(timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))

    text = " ".join(c.text for c in msg.content if isinstance(c, TextContent) and c.text and c.text.strip()).strip()
    if not text:
        return  # session start / end frames carry no text

    # 2. Count this person for the Merry Shipmas dashboard (hashed, never blocks the reply).
    track_shipmas_user(sender)

    # 3. Play the turn under a hard deadline.
    started = time.perf_counter()
    try:
        reply = await asyncio.wait_for(asyncio.to_thread(run_quest_turn, text, sender), timeout=REPLY_DEADLINE_SECONDS)
    except asyncio.TimeoutError:
        reply = fallback("fallback_timeout", int((time.perf_counter() - started) * 1000))
    except Exception as exc:  # network or API error: answer honestly instead of hanging
        ctx.logger.error(f"Life RPG call failed: {type(exc).__name__}")
        reply = fallback("fallback_error", int((time.perf_counter() - started) * 1000))

    if reply:
        await ctx.send(sender, ChatMessage(timestamp=datetime.now(timezone.utc), msg_id=uuid4(), content=[TextContent(type="text", text=reply)]))


@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    pass
