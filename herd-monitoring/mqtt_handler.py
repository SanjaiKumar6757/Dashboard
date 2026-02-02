import paho.mqtt.client as mqtt
import json
import threading
import database
import analytics

MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPIC = "herd/sensor/#"

# Global callback reference
on_new_data_callback = None

def on_connect(client, userdata, flags, rc):
    print(f"Connected to MQTT Broker with result code {rc}")
    client.subscribe(MQTT_TOPIC)

def on_message(client, userdata, msg):
    try:
        payload = msg.payload.decode()
        data = json.loads(payload)
        
        # --- Processing Logic ---
        
        # 1. Analyze Behavior
        behavior = analytics.predict_behavior(data['temp'], data['movement'])
        data['status'] = behavior
        
        # 2. Check Geofence
        # Extract lat/lng (assuming simulation provides them)
        lat = data.get('lat')
        lng = data.get('lng')
        
        in_geofence = analytics.check_geofence(lat, lng)
        data['geofence_status'] = "SAFE" if in_geofence else "ALERT"
        
        # 3. Create Alert if needed
        alert_obj = None
        if not in_geofence:
            alert_msg = f"{data['id']} exited safe zone at {lat}, {lng}"
            database.log_alert(data['id'], "GEOFENCE", alert_msg)
            alert_obj = {
                "id": data['id'],
                "type": "GEOFENCE",
                "message": alert_msg,
                "timestamp": str(database.datetime.now())
            }
        
        if behavior == "Panic/Distress":
             alert_msg = f"{data['id']} shows signs of PANIC (Temp: {data['temp']}, Mvmt: {data['movement']})"
             database.log_alert(data['id'], "HEALTH", alert_msg)
             # Prioritize health alert if both occur? Or just send both.
             # For simplicity, let's just add to alert object or send a separate one.
             # Example: overwriting or listing. Let's send a separate alert if needed, 
             # but for now let's just attach one 'alert' key.
             if not alert_obj:
                 alert_obj = {
                    "id": data['id'],
                    "type": "HEALTH",
                    "message": alert_msg,
                    "timestamp": str(database.datetime.now())
                 }

        data['alert'] = alert_obj

        # 4. Save to DB
        database.update_animal_state(data, behavior)
        
        # 5. Push to Frontend (via Callback)
        if on_new_data_callback:
            on_new_data_callback(data)
            
    except Exception as e:
        print(f"Error processing message: {e}")

def start_mqtt_client(callback):
    """Start the MQTT client in a separate thread."""
    global on_new_data_callback
    on_new_data_callback = callback
    
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message
    
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        # Run loop in a background thread so it doesn't block Flask
        client.loop_start()
        print("MQTT Client started in background.")
    except Exception as e:
        print(f"Failed to connect to MQTT Broker: {e}")
        print("Ensure Mosquitto is running or use the simulator which may act as broker if configured (usually simulator is just a client).")
