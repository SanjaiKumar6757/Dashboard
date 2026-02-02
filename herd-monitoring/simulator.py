import paho.mqtt.client as mqtt
import json
import time
import random
import threading

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
TOPIC_PREFIX = "herd/sensor/"

# Define some "Cows" with initial positions inside the farm
# Farm center approx: 11.12, 78.65
COWS = [
    {"id": "Cow_01", "lat": 11.120, "lng": 78.650, "state": "calm"},
    {"id": "Cow_02", "lat": 11.122, "lng": 78.648, "state": "calm"},
    {"id": "Cow_03", "lat": 11.118, "lng": 78.652, "state": "wander"}, # Will try to leave geofence
    {"id": "Cow_04", "lat": 11.121, "lng": 78.649, "state": "panic"}   # Will have high temp/stats
]

def generate_telemetry(cow):
    """Generate realistic random data based on cow state."""
    
    # Random walk
    cow['lat'] += random.uniform(-0.0005, 0.0005)
    cow['lng'] += random.uniform(-0.0005, 0.0005)
    
    # Base stats
    temp = 38.5
    movement = 0.5
    
    if cow['state'] == 'panic':
        temp = random.uniform(40.0, 42.0)
        movement = random.uniform(3.0, 6.0) # High movement
    elif cow['state'] == 'wander':
        movement = random.uniform(1.0, 2.0)
        temp = random.uniform(38.0, 39.0)
    else: # calm
        temp = random.uniform(37.5, 38.5)
        movement = random.uniform(0.0, 0.5)

    return {
        "id": cow['id'],
        "lat": round(cow['lat'], 6),
        "lng": round(cow['lng'], 6),
        "temp": round(temp, 1),
        "movement": round(movement, 2),
        "timestamp": time.time()
    }

def publish_loop():
    client = mqtt.Client()
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        print(f"Simulator connected to {MQTT_BROKER}")
    except Exception as e:
        print(f"Simulator Connection Error: {e}")
        return

    while True:
        for cow in COWS:
            data = generate_telemetry(cow)
            topic = TOPIC_PREFIX + cow['id']
            payload = json.dumps(data)
            
            client.publish(topic, payload)
            print(f"Published to {topic}: {payload}")
            
        time.sleep(2) # Send updates every 2 seconds

if __name__ == "__main__":
    publish_loop()
