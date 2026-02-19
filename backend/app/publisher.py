import pika
import json
import uuid
from .config import *

def publish_event(event_data: dict):
    event_data["event_id"] = str(uuid.uuid4())

    credentials = pika.PlainCredentials(
        RABBITMQ_USER,
        RABBITMQ_PASSWORD
    )

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=RABBITMQ_HOST,
            credentials=credentials
        )
    )

    channel = connection.channel()

    # Declare main exchange
    channel.exchange_declare(
        exchange="notification_exchange",
        exchange_type="direct",
        durable=True
    )

    # Publish to exchange (NOT directly to queue)
    channel.basic_publish(
        exchange="notification_exchange",
        routing_key="notification_key",
        body=json.dumps(event_data),
        properties=pika.BasicProperties(
            delivery_mode=2  # persistent
        )
    )

    connection.close()
