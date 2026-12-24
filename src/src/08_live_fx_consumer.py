import json
import os
import pandas as pd
from kafka import KafkaConsumer

KAFKA_BROKER = "localhost:9092"
TOPIC_NAME = "brics-fx-live"
OUTPUT_PATH = os.path.join("data", "gold", "gold_fx_live.parquet")

def run_consumer():
    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    consumer = KafkaConsumer(
        TOPIC_NAME,
        bootstrap_servers=KAFKA_BROKER,
        auto_offset_reset="earliest",
        enable_auto_commit=True,
        value_deserializer=lambda m: json.loads(m.decode("utf-8")),
    )
    print(f"[Consumer] Listening on '{TOPIC_NAME}' -> {OUTPUT_PATH}")

    rows = []
    if os.path.exists(OUTPUT_PATH):
        rows = pd.read_parquet(OUTPUT_PATH).to_dict(orient="records")

    for message in consumer:
        event = message.value
        rows.append(event)
        df = pd.DataFrame(rows)
        df_latest = df.sort_values("timestamp").drop_duplicates(subset=["currency"], keep="last")
        df_latest.to_parquet(OUTPUT_PATH, index=False)
        print(f"[Saved] Updated {OUTPUT_PATH} with {event['currency']} = {event['rate']}")

if __name__ == "__main__":
    run_consumer()