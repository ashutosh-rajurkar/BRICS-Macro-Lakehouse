import json
import time
from datetime import datetime, timezone
import requests
from kafka import KafkaProducer

KAFKA_BROKER = "localhost:9092"
TOPIC_NAME = "brics-fx-live"
# Free API: USD base to BRICS+ currencies
FX_URL = "https://api.frankfurter.dev/v1/latest?from=USD&to=BRL,INR,CNY,ZAR"

def create_producer():
    return KafkaProducer(
        bootstrap_servers=KAFKA_BROKER,
        value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    )

def run_producer(poll_seconds=60):
    producer = create_producer()
    print(f"[Producer] Connected to Kafka at {KAFKA_BROKER}. Publishing to '{TOPIC_NAME}'...")

    while True:
        try:
            resp = requests.get(FX_URL, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            ts = datetime.now(timezone.utc).isoformat()

            for currency, rate in data.get("rates", {}).items():
                event = {
                    "timestamp": ts,
                    "base": "USD",
                    "currency": currency,
                    "rate": float(rate),
                    "api_date": data.get("date"),
                }
                producer.send(TOPIC_NAME, value=event)
                print(f"[Sent] 1 USD = {rate} {currency} ({ts})")

            producer.flush()
        except Exception as e:
            print(f"[Producer Error] {e}")

        time.sleep(poll_seconds)

if __name__ == "__main__":
    run_producer()