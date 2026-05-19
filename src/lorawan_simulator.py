import json
import time
import random
import paho.mqtt.client as mqtt

MQTT_SERVER = "broker.hivemq.com"
TOPIC = "gcs/lorawan/up"

fcnt = 0

client = mqtt.Client()
client.connect(MQTT_SERVER, 1883, 60)

while True:
    fcnt += 1

    payload = {
        "end_device_ids": {
            "device_id": "gcs-device"
        },
        "uplink_message": {
            "f_cnt": fcnt,
            "decoded_payload": {
                "temperature": random.randint(20, 35)
            }
        }
    }

    client.publish(TOPIC, json.dumps(payload))

    print(f"Sent LoRaWAN uplink | FCnt: {fcnt}")
    time.sleep(2)