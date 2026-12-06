
def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
from concurrent.futures import ThreadPoolExecutor

def test_create_conversation(client):
    payload = {
        "call_id": "TEST-CALL-001",
        "messages": [
            {
                "role": "user",
                "content": "Hello"
            },
            {
                "role": "assistant",
                "content": "How can I help?"
            }
        ]
    }

    response = client.post(
        "/conversations",
        json=payload
    )

    assert response.status_code == 201
    assert response.json()["call_id"] == "TEST-CALL-001"
    assert response.json()["message_count"] == 2


def test_retrieve_conversation(client):
    payload = {
        "call_id": "TEST-CALL-002",
        "messages": [
            {
                "role": "user",
                "content": "I need help."
            }
        ]
    }

    client.post("/conversations", json=payload)

    response = client.get(
        "/conversations/TEST-CALL-002"
    )

    assert response.status_code == 200
    assert response.json()["call_id"] == "TEST-CALL-002"
    assert response.json()["messages"][0]["content"] == "I need help."


def test_duplicate_call_id(client):
    payload = {
        "call_id": "TEST-CALL-003",
        "messages": [
            {
                "role": "user",
                "content": "Hello"
            }
        ]
    }

    first_response = client.post(
        "/conversations",
        json=payload
    )

    second_response = client.post(
        "/conversations",
        json=payload
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_blank_call_id_is_rejected(client):
    payload = {
        "call_id": "   ",
        "messages": [
            {
                "role": "user",
                "content": "Hello"
            }
        ]
    }

    response = client.post(
        "/conversations",
        json=payload
    )

    assert response.status_code == 422


def test_invalid_role_is_rejected(client):
    payload = {
        "call_id": "TEST-CALL-004",
        "messages": [
            {
                "role": "customer",
                "content": "Hello"
            }
        ]
    }

    response = client.post(
        "/conversations",
        json=payload
    )

    assert response.status_code == 422


def test_missing_conversation_returns_404(client):
    response = client.get(
        "/conversations/DOES-NOT-EXIST"
    )

    assert response.status_code == 404




def test_concurrent_create_conversations(client):
    def create_conversation(index):
        payload = {
            "call_id": f"CONCURRENT-CALL-{index}",
            "messages": [
                {
                    "role": "user",
                    "content": f"Concurrent test message {index}"
                }
            ]
        }

        return client.post(
            "/conversations",
            json=payload
        )

    with ThreadPoolExecutor(max_workers=8) as executor:
        responses = list(
            executor.map(create_conversation, range(8))
        )

    # Every request should create a conversation successfully.
    assert all(
        response.status_code == 201
        for response in responses
    )

    # Every request should have a unique call_id.
    call_ids = [
        response.json()["call_id"]
        for response in responses
    ]

    assert len(call_ids) == 8
    print("Returned call IDs:", call_ids)
    assert len(set(call_ids)) == 8, (
    f"Duplicate response call_ids: {call_ids}"
)
