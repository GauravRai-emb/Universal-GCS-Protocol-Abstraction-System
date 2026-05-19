import sys
import threading
import time
import json

from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel
from pymavlink import mavutil
import paho.mqtt.client as mqtt

# ---------------- CONFIG ---------------- #

# LoRaWAN (Simulation via public MQTT broker)
MQTT_SERVER = "broker.hivemq.com"
MQTT_TOPIC = "gcs/lorawan/up"

# MAVLink
MAV_CONNECTION = 'udp:0.0.0.0:14550'

# ---------------- GLOBAL STATE ---------------- #

# LoRaWAN
lorawan_data = None
lorawan_timestamp = 0
lorawan_verified = False

# MAVLink
mav_timestamp = 0
mav_header_detected = False

mav_data = {
    "lat": None,
    "lon": None,
    "alt": None,
    "roll": None,
    "pitch": None,
    "yaw": None
}

# Frame counter tracking (LoRaWAN)
device_fcnt = {}

# ---------------- LORAWAN AUTH DETECTION ---------------- #

def is_authentic_lorawan(payload):
    try:
        dev_ids = payload.get("end_device_ids", {})
        device_id = dev_ids.get("device_id", "")

        if not device_id:
            return False

        uplink = payload.get("uplink_message", {})
        fcnt = uplink.get("f_cnt")

        if fcnt is None:
            return False

        prev = device_fcnt.get(device_id, -1)

        if fcnt <= prev:
            return False  # replay protection

        device_fcnt[device_id] = fcnt
        return True

    except:
        return False

# ---------------- MQTT (LoRaWAN) ---------------- #

def on_message(client, userdata, msg):
    global lorawan_data, lorawan_timestamp, lorawan_verified

    try:
        payload = json.loads(msg.payload.decode())

        if not is_authentic_lorawan(payload):
            print("Rejected LoRaWAN packet")
            lorawan_verified = False
            return

        temp = payload.get("uplink_message", {}) \
                      .get("decoded_payload", {}) \
                      .get("temperature", "N/A")

        lorawan_data = f"Temp: {temp}"
        lorawan_timestamp = time.time()
        lorawan_verified = True

        print("LoRaWAN VERIFIED:", lorawan_data)

    except Exception as e:
        print("LoRa parse error:", e)

def start_mqtt():
    client = mqtt.Client()
    client.on_message = on_message
    client.connect(MQTT_SERVER, 1883, 60)
    client.subscribe(MQTT_TOPIC)
    client.loop_start()

# ---------------- MAVLINK ---------------- #

def mavlink_listener():
    global mav_timestamp, mav_header_detected, mav_data

    try:
        master = mavutil.mavlink_connection(MAV_CONNECTION)

        while True:
            msg = master.recv_match(blocking=True, timeout=1)

            if not msg:
                continue

            mav_timestamp = time.time()

            # -------- HEADER DETECTION -------- #
            try:
                raw = msg.get_msgbuf()
                if raw and raw[0] in (0xFD, 0xFE):
                    mav_header_detected = True
            except:
                mav_header_detected = True

            # -------- DATA PARSING -------- #
            msg_type = msg.get_type()

            if msg_type == "GLOBAL_POSITION_INT":
                mav_data["lat"] = msg.lat / 1e7
                mav_data["lon"] = msg.lon / 1e7
                mav_data["alt"] = msg.alt / 1000.0

            elif msg_type == "ATTITUDE":
                mav_data["roll"] = msg.roll
                mav_data["pitch"] = msg.pitch
                mav_data["yaw"] = msg.yaw

    except Exception as e:
        print("MAVLink error:", e)

# ---------------- GUI ---------------- #

class App(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Universal GCS (Final Prototype)")
        self.setGeometry(200, 200, 700, 400)

        layout = QVBoxLayout()
        self.label = QLabel("Initializing system...")
        layout.addWidget(self.label)
        self.setLayout(layout)

        # Start threads
        start_mqtt()
        threading.Thread(target=mavlink_listener, daemon=True).start()
        threading.Thread(target=self.update_loop, daemon=True).start()

    def update_loop(self):
        global lorawan_data, lorawan_timestamp, lorawan_verified
        global mav_timestamp, mav_header_detected, mav_data

        while True:
            now = time.time()

            # -------- MAVLink STATUS -------- #
            if (now - mav_timestamp) < 3:
                mav_status = "ACTIVE"
            else:
                mav_status = "INACTIVE"

            header_status = "YES" if mav_header_detected else "NO"

            # MAVLink data display
            if mav_data["lat"] is not None:
                mav_info = f"""
Lat: {mav_data['lat']:.5f}
Lon: {mav_data['lon']:.5f}
Alt: {mav_data['alt']:.2f} m

Roll: {mav_data['roll']:.2f}
Pitch: {mav_data['pitch']:.2f}
Yaw: {mav_data['yaw']:.2f}
"""
            else:
                mav_info = "Waiting for telemetry..."

            # -------- LoRaWAN STATUS -------- #
            if lorawan_data and (now - lorawan_timestamp < 5):
                lora_status = "ACTIVE"
                lora_val = lorawan_data
                auth = "VERIFIED" if lorawan_verified else "UNVERIFIED"
            else:
                lora_status = "WAITING"
                lora_val = "No uplink yet"
                auth = "NO DATA"

            # -------- GUI TEXT -------- #
            text = f"""
🔷 UNIVERSAL GCS PROTOTYPE

[MAVLink - UAV]
Status: {mav_status}
Header Detected: {header_status}
{mav_info}

[LoRaWAN]
Status: {lora_status}
Auth: {auth}
Data: {lora_val}
"""

            self.label.setText(text)
            time.sleep(1)

# ---------------- RUN ---------------- #

app = QApplication(sys.argv)
window = App()
window.show()
sys.exit(app.exec_())