from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import database
from mqtt_handler import start_mqtt_client

app = Flask(__name__)
app.config['SECRET_KEY'] = 'secret!'
# Use threading for Windows compatibility and simplicity
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Initialize DB on start
database.init_db()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/history/<animal_id>')
def get_animal_history(animal_id):
    """API to fetch history for charts"""
    data = database.get_history(animal_id)
    return jsonify(data)

@app.route('/api/latest')
def get_latest():
    """API to fetch latest state of all animals"""
    data = database.get_latest_data()
    return jsonify(data)

def handle_new_data(data):
    """Callback function triggered by MQTT handler when new data arrives."""
    # This runs in the MQTT thread context, so use socketio.emit
    # 'data' already contains processed fields (status, geofence check, etc.)
    socketio.emit('update', data)
    
    # If there's an alert, emit specifically
    if data.get('alert'):
        socketio.emit('alert', data['alert'])

# Start MQTT in background
# We pass the callback function so MQTT can push data to WebSockets
start_mqtt_client(handle_new_data)

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
