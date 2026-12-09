
import serial
import requests
import time
import os

# ==============================
# LINE BOT CONFIGURATION
# ==============================

CHANNEL_ACCESS_TOKEN = os.environ["LINE_CHANNEL_ACCESS_TOKEN"]
USER_ID = os.environ["LINE_USER_ID"]

LINE_URL = "https://api.line.me/v2/bot/message/push"

# ==============================
# ARDUINO CONFIGURATION
# ==============================

arduino = serial.Serial("COM2", 9600, timeout=1)
time.sleep(2)

GAS_LIMIT = 70
ALERT_INTERVAL = 5

# ==============================
# SYSTEM STATUS
# ==============================

gas_detected = False
valve_closing = False
valve_closed = False

last_alert_time = 0


# ==============================
# SEND LINE MESSAGE
# ==============================

def send_line(message):

    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + CHANNEL_ACCESS_TOKEN
    }

    data = {
        "to": USER_ID,
        "messages": [
            {
                "type": "text",
                "text": message
            }
        ]
    }

    try:
        response = requests.post(
            LINE_URL,
            headers=headers,
            json=data,
            timeout=10
        )

        if response.status_code == 200:
            print("ส่ง LINE สำเร็จ:", message)
        else:
            print("LINE Error:", response.text)

    except requests.RequestException as e:
        print("Connection Error:", e)


# ==============================
# MAIN PROGRAM
# ==============================

print("Gas Leak Monitoring Started")

try:

    while True:

        data = arduino.readline().decode(
            "utf-8", errors="ignore"
        ).strip()

        if not data:
            continue

        print("Arduino:", data)

        # --------------------------
        # READ GAS FLOW
        # --------------------------

        if data.startswith("Gas Flow:"):

            gas_value = int(
                data.split(":")[1].replace("%", "").strip()
            )

            current_time = time.monotonic()

            # Gas leak detected
            if gas_value > GAS_LIMIT:

                if not gas_detected:

                    gas_detected = True
                    valve_closed = False
                    last_alert_time = 0

                # Send warning every 5 seconds
                if current_time - last_alert_time >= ALERT_INTERVAL:

                    send_line("!!!ตรวจพบแก็สรั่ว!!!")

                    last_alert_time = current_time

            else:

                gas_detected = False
                last_alert_time = 0

        # --------------------------
        # VALVE START CLOSING
        # --------------------------

        elif data == "CLOSING_VALVE":

            if not valve_closing:

                valve_closing = True

                send_line("กำลังปิดวาล์ว")

        # --------------------------
        # VALVE CLOSED
        # --------------------------

        elif data == "VALVE_CLOSED":

            if not valve_closed:

                valve_closed = True
                valve_closing = False

                send_line(
                    "ปิดวาล์วแล้วโปรดไปตรวจสอบพื้นที่"
                    "ที่แก็สรั่วโดยทันที"
                )

except KeyboardInterrupt:

    print("หยุดระบบ")

finally:

    arduino.close()


