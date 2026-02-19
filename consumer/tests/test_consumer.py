import json
import pytest
from consumer import process_event


# -----------------------------
# Dummy Classes
# -----------------------------

class DummyMethod:
    delivery_tag = 1


class DummyProperties:
    def __init__(self, headers=None):
        self.headers = headers or {}


class DummyChannel:
    def __init__(self):
        self.acked = False
        self.nacked = False
        self.published = []
        self.moved_to_dlq = False

    def basic_ack(self, delivery_tag):
        self.acked = True

    def basic_nack(self, delivery_tag, requeue=False):
        self.nacked = True
        if not requeue:
            self.moved_to_dlq = True

    def basic_publish(self, exchange, routing_key, body, properties):
        self.published.append(properties.headers)


# -----------------------------
# Test 1: Success Path
# -----------------------------

def test_process_event_success(monkeypatch):
    def mock_connect_db():
        class DummyConn:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                pass
            def cursor(self):
                class DummyCursor:
                    def __enter__(self):
                        return self
                    def __exit__(self, *args):
                        pass
                    def execute(self, *args, **kwargs):
                        pass
                return DummyCursor()
            def commit(self):
                pass
        return DummyConn()

    monkeypatch.setattr("consumer.connect_db", mock_connect_db)

    channel = DummyChannel()
    method = DummyMethod()
    props = DummyProperties()

    body = json.dumps({
        "event_id": "123",
        "user_id": "550e8400-e29b-41d4-a716-446655440000",
        "event_type": "user_registered",
        "message": "Hello"
    }).encode()

    process_event(channel, method, props, body)

    assert channel.acked is True


# -----------------------------
# Test 2: Retry Logic
# -----------------------------

def test_retry_logic():
    channel = DummyChannel()
    method = DummyMethod()
    props = DummyProperties(headers={"retry_count": 0})

    body = json.dumps({
        "event_id": "123",
        "user_id": "550e8400-e29b-41d4-a716-446655440000",
        "event_type": "force_error",
        "message": "Retry test"
    }).encode()

    process_event(channel, method, props, body)

    assert channel.published[0]["retry_count"] == 1
    assert channel.acked is True


# -----------------------------
# Test 3: Max Retry → DLQ
# -----------------------------

def test_max_retry_moves_to_dlq():
    channel = DummyChannel()
    method = DummyMethod()
    props = DummyProperties(headers={"retry_count": 3})

    body = json.dumps({
        "event_id": "123",
        "user_id": "550e8400-e29b-41d4-a716-446655440000",
        "event_type": "force_error",
        "message": "Retry test"
    }).encode()

    process_event(channel, method, props, body)

    assert channel.moved_to_dlq is True
