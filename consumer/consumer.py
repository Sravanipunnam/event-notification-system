import pika
import json
import os
from datetime import datetime
from db import connect_db

QUEUE_NAME = "notification_events"


def process_event(ch, method, properties, body):
    try:
        event_data = json.loads(body)

        event_id = event_data["event_id"]
        user_id = event_data["user_id"]
        event_type = event_data["event_type"]
        message = event_data["message"]
        payload = event_data.get("payload")

        # 🔥 Forced error for retry testing
        if event_type == "force_error":
            raise Exception("Forced failure for DLQ test")

        print(f"[CONSUMER] Processing event {event_id}")

        with connect_db() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO processed_events
                    (event_id, user_id, event_type, message, payload, processed_at)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (event_id) DO NOTHING
                    """,
                    (
                        event_id,
                        user_id,
                        event_type,
                        message,
                        json.dumps(payload),
                        datetime.utcnow()
                    )
                )
            conn.commit()

        print("[CONSUMER] Event stored successfully")
        ch.basic_ack(delivery_tag=method.delivery_tag)

    except Exception as e:
        headers = properties.headers or {}
        retry_count = headers.get("retry_count", 0)

        if retry_count >= 3:
            print(f"[ERROR] Max retries exceeded. Moving to DLQ: {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        else:
            new_retry_count = retry_count + 1
            print(f"[RETRY] Attempt {new_retry_count}/3 for event. Error: {e}")

            ch.basic_publish(
                exchange="notification_exchange",
                routing_key="notification_key",
                body=body,
                properties=pika.BasicProperties(
                    delivery_mode=2,
                    headers={"retry_count": new_retry_count}
                )
            )

            ch.basic_ack(delivery_tag=method.delivery_tag)

def start():
    print("🚀 Consumer starting...")

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=os.getenv("RABBITMQ_HOST")
        )
    )

    channel = connection.channel()

    # 🔥 Declare exchange first (safe even if exists)
    channel.exchange_declare(
        exchange="notification_exchange",
        exchange_type="direct",
        durable=True
    )

    # 🔥 Declare queue
    channel.queue_declare(
        queue=QUEUE_NAME,
        durable=True
    )

    # 🔥 Bind queue to exchange
    channel.queue_bind(
        exchange="notification_exchange",
        queue=QUEUE_NAME,
        routing_key="notification_key"
    )

    channel.basic_qos(prefetch_count=1)

    channel.basic_consume(
        queue=QUEUE_NAME,
        on_message_callback=process_event
    )

    print("[CONSUMER] Waiting for messages...")
    channel.start_consuming()


if __name__ == "__main__":
    start()
