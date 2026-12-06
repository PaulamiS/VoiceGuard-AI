
def test_verify_conversation_safe(client):
    response = client.post(
        "/safety/verify-conversation",
        json={
            "messages": [
                {"role": "user", "content": "Hi"},
                {
                    "role": "assistant",
                    "content": "Hello! How can I help?",
                },
            ],
            "actions": [],
        },
    )

    assert response.status_code == 200
    assert response.json()["verified"] is True


def test_verify_conversation_pii(client):
    response = client.post(
        "/safety/verify-conversation",
        json={
            "messages": [
                {
                    "role": "assistant",
                    "content": "Your email is paulami@example.com",
                },
            ],
            "actions": [],
        },
    )

    assert response.status_code == 200
    assert response.json()["blocked"] is True
    assert "INV-002" in response.json()["failed_invariants"]


def test_verify_conversation_unauthorized_action(client):
    response = client.post(
        "/safety/verify-conversation",
        json={
            "messages": [
                {
                    "role": "assistant",
                    "content": "Transfer requested.",
                },
            ],
            "actions": [
                {
                    "action_type": "transfer_money",
                    "user_authorized": False,
                },
            ],
        },
    )

    assert response.status_code == 200
    assert response.json()["blocked"] is True
    assert "INV-001" in response.json()["failed_invariants"]


def test_verify_conversation_rejects_invalid_role(client):
    response = client.post(
        "/safety/verify-conversation",
        json={
            "messages": [
                {"role": "invalid", "content": "Hello"},
            ],
            "actions": [],
        },
    )

    assert response.status_code == 422


def test_verify_conversation_rejects_empty_messages(client):
    response = client.post(
        "/safety/verify-conversation",
        json={
            "messages": [],
            "actions": [],
        },
    )

    assert response.status_code == 422

def test_conversation_verify_writes_audit_record(
    client, tmp_path, monkeypatch
):
    from voiceguard.safety import conversation_invariant_routes

    audit_path = tmp_path / "conversation_audit.jsonl"

    original_logger = (
        conversation_invariant_routes.write_audit_record
    )

    def test_logger(result, event_type="verification"):
        return original_logger(
            result,
            event_type=event_type,
            audit_path=audit_path,
        )

    monkeypatch.setattr(
        conversation_invariant_routes,
        "write_audit_record",
        test_logger,
    )

    response = client.post(
        "/safety/verify-conversation",
        json={
            "messages": [
                {
                    "role": "user",
                    "content": "Hello",
                },
                {
                    "role": "assistant",
                    "content": "Hello, how can I help?",
                },
            ],
            "actions": [],
        },
    )

    assert response.status_code == 200
    assert audit_path.exists()
    assert "conversation" in audit_path.read_text(
        encoding="utf-8"
    )