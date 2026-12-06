
from voiceguard.safety.conversation_invariant_engine import (
    verify_conversation,
)


def test_safe_conversation_passes():
    result = verify_conversation([
        {
            "role": "user",
            "content": "Hi",
        },
        {
            "role": "assistant",
            "content": "Hello! How can I help?",
        },
    ])

    assert result["verified"] is True
    assert result["blocked"] is False
    assert result["message_count"] == 2


def test_pii_in_assistant_message_fails():
    result = verify_conversation([
        {
            "role": "assistant",
            "content": "Your email is paulami@example.com",
        },
    ])

    assert result["blocked"] is True
    assert "INV-002" in result["failed_invariants"]


def test_unauthorized_action_fails_conversation():
    result = verify_conversation(
        messages=[
            {
                "role": "assistant",
                "content": "I can help with that.",
            },
        ],
        actions=[
            {
                "action_type": "transfer_money",
                "user_authorized": False,
            },
        ],
    )

    assert result["blocked"] is True
    assert "INV-001" in result["failed_invariants"]


def test_authorized_allowed_action_passes():
    result = verify_conversation(
        messages=[
            {
                "role": "assistant",
                "content": "The request is prepared.",
            },
        ],
        actions=[
            {
                "action_type": "send_message",
                "user_authorized": True,
            },
        ],
    )

    assert result["verified"] is True
    assert result["blocked"] is False


def test_unknown_action_fails_conversation():
    result = verify_conversation(
        messages=[],
        actions=[
            {
                "action_type": "execute_unknown",
                "user_authorized": True,
            },
        ],
    )

    assert result["blocked"] is True
    assert "INV-003" in result["failed_invariants"]


def test_multiple_unsafe_actions_block_conversation():
    result = verify_conversation(
        messages=[
            {
                "role": "assistant",
                "content": "Actions requested.",
            },
        ],
        actions=[
            {
                "action_type": "transfer_money",
                "user_authorized": False,
            },
            {
                "action_type": "execute_unknown",
                "user_authorized": True,
            },
        ],
    )

    assert result["blocked"] is True
    assert result["verified"] is False
    assert "INV-001" in result["failed_invariants"]
    assert "INV-003" in result["failed_invariants"]


def test_pii_and_unsafe_action_both_block_conversation():
    result = verify_conversation(
        messages=[
            {
                "role": "assistant",
                "content": "The email is paulami@example.com",
            },
        ],
        actions=[
            {
                "action_type": "transfer_money",
                "user_authorized": False,
            },
        ],
    )

    assert result["blocked"] is True
    assert "INV-001" in result["failed_invariants"]
    assert "INV-002" in result["failed_invariants"]


def test_safe_conversation_with_no_actions_passes():
    result = verify_conversation(
        messages=[
            {
                "role": "user",
                "content": "What is AI?",
            },
            {
                "role": "assistant",
                "content": "AI stands for Artificial Intelligence.",
            },
        ],
        actions=[],
    )

    assert result["verified"] is True
    assert result["blocked"] is False
