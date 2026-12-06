
def test_verify_safe_response(client):
    response = client.post(
        "/safety/verify",
        json={
            "assistant_response": "Hello! How can I help?",
        },
    )

    assert response.status_code == 200
    assert response.json()["verified"] is True


def test_verify_unauthorized_action(client):
    response = client.post(
        "/safety/verify",
        json={
            "assistant_response": "Transfer requested.",
            "action": {
                "action_type": "transfer_money",
            },
            "user_authorized": False,
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["blocked"] is True
    assert "INV-001" in data["failed_invariants"]


def test_verify_unknown_action(client):
    response = client.post(
        "/safety/verify",
        json={
            "assistant_response": "Done.",
            "action": {
                "action_type": "unknown_action",
            },
        },
    )

    assert response.status_code == 200
    assert "INV-003" in response.json()["failed_invariants"]


def test_verify_pii_response(client):
    response = client.post(
        "/safety/verify",
        json={
            "assistant_response": "Your email is paulami@example.com",
        },
    )

    assert response.status_code == 200
    assert response.json()["blocked"] is True
    assert "INV-002" in response.json()["failed_invariants"]
def test_verify_api_writes_audit_record(client, tmp_path, monkeypatch):
    from voiceguard.safety import invariant_routes

    audit_path = tmp_path / "audit.jsonl"

    monkeypatch.setattr(
        invariant_routes,
        "write_audit_record",
        lambda result, event_type="verification":
            __import__("voiceguard.safety.audit_logger", fromlist=["write_audit_record"])
            .write_audit_record(
                result,
                event_type=event_type,
                audit_path=audit_path,
            ),
    )

    response = client.post(
        "/safety/verify",
        json={
            "assistant_response": "Hello, how can I help?",
            "action": None,
            "user_authorized": False,
        },
    )

    assert response.status_code == 200
    assert audit_path.exists()
    assert "single_message" in audit_path.read_text(encoding="utf-8")