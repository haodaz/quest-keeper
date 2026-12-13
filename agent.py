"""
Quest Keeper: an ASI:One agent that turns your to-do list into an RPG quest board.

Hosted on Agentverse (Agent() picks up its identity there). To run it yourself instead, set AGENT_SEED and
AGENT_MAILBOX=true and run `python agent.py`.
"""

import os

from uagents import Agent

from protocols import protocol

if os.getenv("AGENT_SEED"):
    agent = Agent(name="quest-keeper", seed=os.environ["AGENT_SEED"], port=int(os.getenv("AGENT_PORT", "8001")), mailbox=os.getenv("AGENT_MAILBOX", "true") == "true")
else:
    agent = Agent()  # Agentverse hosted

agent.include(protocol, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
