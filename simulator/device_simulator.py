import requests
import random
import time

DEVICE_ID = 3  # Change this to match an existing device ID in your database
API_URL = f"http://127.0.0.1:8080/devices/{DEVICE_ID}/telemetry" #Change this to match your URL
DEVICE_API_KEY = "650481c8f606a404a48397eab0b40872"  # Change this to match the API key of the device

# Metric posted
METRICS = [
    "temperature",
    "humidity",
    "battery"
]

# Function to get generate random metric type values
def generate_value(metric):
    if metric == "temperature":
        return round(random.uniform(20, 25), 2)

    if metric == "humidity":
        return random.randint(40, 60)

    if metric == "battery":
        return round(random.uniform(3.5, 4.2), 2)


print(f"{'\033[92m'}INFO{'\033[0m'}:\tStarting device simulator for Device ID:", DEVICE_ID)
print(f"{'\033[92m'}INFO{'\033[0m'}:\t(Press CTRL+C to quit)")

# Method loop
while True:
    metric = random.choice(METRICS)

    payload = {
        "metric_type": metric,
        "value": generate_value(metric)
    }

    headers = {
        "Authorization": f"Bearer {DEVICE_API_KEY}"
    }

    try:
        response = requests.post(
        API_URL,
        json=payload,
        headers=headers
    )

        print(f"{'\033[92m'}INFO{'\033[0m'}:\tSent:", payload, "| Status:", response.status_code)

    except Exception as e:
        print("\033[91mFAIL\033[0m:\tError sending telemetry:", e)

    time.sleep(5)