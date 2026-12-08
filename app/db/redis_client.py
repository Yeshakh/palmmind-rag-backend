
import json

import redis

from app.core.config import settings


redis_client = redis.Redis.from_url(
    settings.REDIS_URL,
    decode_responses=True,
)


def save_message(
    session_id: str,
    role: str,
    content: str,
) -> None:
    """Save a message to a conversation's Redis history."""

    if role not in {"user", "assistant"}:
        raise ValueError("Role must be 'user' or 'assistant'.")

    key = f"chat:{session_id}"

    message = {
        "role": role,
        "content": content,
    }

    redis_client.rpush(key, json.dumps(message))

    # Keep only the latest 20 messages.
    redis_client.ltrim(key, -20, -1)

    # Automatically expire inactive conversations after 24 hours.
    redis_client.expire(key, 86400)


def get_history(session_id: str) -> list[dict[str, str]]:
    """Retrieve a conversation's message history."""

    key = f"chat:{session_id}"

    messages = redis_client.lrange(key, 0, -1)

    return [
        json.loads(message)
        for message in messages
    ]


def clear_history(session_id: str) -> None:
    """Delete a conversation's history."""

    key = f"chat:{session_id}"

    redis_client.delete(key)
