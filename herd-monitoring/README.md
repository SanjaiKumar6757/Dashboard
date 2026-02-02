# IoT Geospatial Security & Health Monitoring Dashboard

A full-stack IoT dashboard for monitoring herd health and geofencing security.

## Features
- **Real-time Map**: Visualizes animal positions on a Leaflet map.
- **Geofencing**: Alert when animals leave the defined safe zone.
- **AI Behavior Analysis**: Predicts "Resting", "Grazing", or "Panic" based on sensor data.
- **Live Dashboard**: Updates instantly via WebSockets (Socket.IO).

## How to Run
See [walkthrough.md](walkthrough.md) for detailed instructions.

## Tech Stack
- **Backend**: Python, Flask, Flask-SocketIO, SQLite, Paho-MQTT
- **AI/Analytics**: Scikit-learn, NumPy
- **Frontend**: HTML5, CSS3 (Glassmorphism), JavaScript, Leaflet.js, Chart.js
