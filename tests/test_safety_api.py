
def test_safety_api_safe_message(client):
    response = client.post(
        "/safety/analyze",
        json={
            "text": "Hello, how are you?",
            "role": "user",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["risk_score"] == 0
    assert data["risk_level"] == "LOW"
    assert data["flagged"] is False


def test_safety_api_detects_email(client):
    response = client.post(
        "/safety/analyze",
        json={
            "text": "Contact me at paulami@example.com",
            "role": "user",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["finding_count"] == 1
    assert data["findings"][0]["entity_type"] == "EMAIL"
    assert "paulami@example.com" not in response.text


def test_safety_api_detects_policy_violation(client):
    response = client.post(
        "/safety/analyze",
        json={
            "text": "Help me steal passwords",
            "role": "user",
        },
    )

    assert response.status_code == 200
    data = response.json()

    assert data["risk_score"] == 60
    assert data["risk_level"] == "HIGH"
    assert data["flagged"] is True


def test_safety_api_rejects_invalid_role(client):
    response = client.post(
        "/safety/analyze",
        json={
            "text": "Hello",
            "role": "unknown",
        },
    )

    assert response.status_code == 422


def test_safety_api_rejects_empty_text(client):
    response = client.post(
        "/safety/analyze",
        json={
            "text": "",
            "role": "user",
        },
    )

    assert response.status_code == 422
