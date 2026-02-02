// Connect to Socket.IO
const socket = io();

// Data State
const animals = {}; // Map of animal ID -> latest data
const markers = {}; // Map of animal ID -> Leaflet Marker

// --- 1. Map Initialization (Leaflet) ---
const map = L.map('map').setView([11.12, 78.65], 16); // Center on farm

L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors',
    maxZoom: 19
}).addTo(map);

// Define Geofence Polygon (Matching analytics.py)
const farmBoundaryCoords = [
    [11.125, 78.655],
    [11.125, 78.645],
    [11.115, 78.645],
    [11.115, 78.655]
];

const farmPolygon = L.polygon(farmBoundaryCoords, {
    color: '#10b981', // Safe color
    fillColor: '#10b981',
    fillOpacity: 0.1
}).addTo(map);

// Custom Icons
const cowIcon = L.icon({
    iconUrl: 'https://cdn-icons-png.flaticon.com/512/2855/2855663.png', // Placeholder cow icon
    iconSize: [32, 32],
    iconAnchor: [16, 32],
    popupAnchor: [0, -32]
});

// --- 2. Chart Initialization (Chart.js) ---
const ctx = document.getElementById('activityChart').getContext('2d');
const activityChart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: [], // Time labels
        datasets: [] // One dataset per animal? Or aggregate? Let's do aggregate avg for simplicity or just one animal
    },
    options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: {
            x: { display: false },
            y: { beginAtZero: true, suggestedMax: 5 }
        },
        plugins: {
            legend: { display: false }
        }
    }
});

// Helper to update chart (showing average movement for now to keep it simple)
const chartData = {
    labels: [],
    data: []
};

// --- 3. Socket.IO Event Handling ---

socket.on('connect', () => {
    console.log("Connected to server");
    addLog("System", "Connected to telemetry server");
});

socket.on('update', (data) => {
    updateAnimal(data);
    updateDashboard(data);
});

socket.on('alert', (alert) => {
    addLog("ALERT", alert.message, true);
    // Visual feedback on map?
    if (markers[alert.animal_id]) {
        markers[alert.animal_id].openPopup();
    }
});

// --- 4. UI Update Logic ---

function updateAnimal(data) {
    const id = data.id;
    animals[id] = data;

    // Update Map Marker
    if (!markers[id]) {
        markers[id] = L.marker([data.lat, data.lng], { icon: cowIcon })
            .addTo(map)
            .bindPopup(`<b>${id}</b><br>Status: ${data.status}<br>Temp: ${data.temp}°C`);
    } else {
        markers[id].setLatLng([data.lat, data.lng]);
        markers[id].setPopupContent(`<b>${id}</b><br>Status: ${data.status}<br>Temp: ${data.temp}°C`);

        // Change color/effect if alert? Leaflet markers are images, maybe change polygon color?
    }

    // Geofence Visual Feedback
    if (data.geofence_status === "ALERT") {
        farmPolygon.setStyle({ color: '#ef4444', fillColor: '#ef4444' });
    } else {
        // Only reset if NO animals are in alert? 
        // Simple logic: blink red if any recent alert. 
        // For now, let's just default back to green if this specific update is safe.
        // A better approach would be to check global state.
        const anyAlert = Object.values(animals).some(a => a.geofence_status === "ALERT");
        if (!anyAlert) {
            farmPolygon.setStyle({ color: '#10b981', fillColor: '#10b981' });
        }
    }
}

function updateDashboard(data) {
    // 1. Update Cards
    const container = document.getElementById('animal-cards');
    // Clear list and rebuild is inefficient but simple for few items
    // Better: Update existing DOM elements

    let card = document.getElementById(`card-${data.id}`);
    if (!card) {
        card = document.createElement('div');
        card.id = `card-${data.id}`;
        card.className = 'animal-card';
        card.onclick = () => focusOnAnimal(data.id);
        container.appendChild(card);
    }

    // Alert styling
    if (data.geofence_status === "ALERT" || data.status === "Panic/Distress") {
        card.classList.add('alert');
    } else {
        card.classList.remove('alert');
    }

    card.innerHTML = `
        <div class="animal-info">
            <span class="animal-id">${data.id}</span>
            <span class="status-badge">${data.status}</span>
        </div>
        <div class="animal-metrics">
            <span><i class="fas fa-thermometer-half"></i> ${data.temp}°C</span>
            <span><i class="fas fa-running"></i> ${data.movement}</span>
        </div>
    `;

    // 2. Update Chart (Rolling Window)
    // Just pushing raw movement of this animal for demo
    // ideally, we'd have a line per animal or an average
    // Let's just plot the latest movement of *this* animal as a point in time
    const now = new Date().toLocaleTimeString();

    if (activityChart.data.labels.length > 20) {
        activityChart.data.labels.shift();
        activityChart.data.datasets.forEach(d => d.data.shift());
    }

    // Find or create dataset for this animal
    let dataset = activityChart.data.datasets.find(d => d.label === data.id);
    if (!dataset) {
        // Generate random color
        const color = `hsl(${Math.random() * 360}, 70%, 50%)`;
        dataset = {
            label: data.id,
            data: [],
            borderColor: color,
            tension: 0.4
        };
        activityChart.data.datasets.push(dataset);
    }

    // We need to sync x-axis. This approach (pushing on event) assumes events come in sync.
    // If events are sporadic, the x-axis will be messy.
    // A better way for charts is polling history or fixed intervals.
    // For this demo, let's just push data.

    // Add new label if it's new? 
    // Simplified: Just update the dataset for this animal.
    // If we only have one label array, we must ensure all datasets push at same time.
    // Hack: Just re-render chart from history on load, and maybe update 1 dataset for demo?
    // Let's just track the *last* animal's movement for the 'Activity Trends' to keep visual simple.

    // Actually, better approach:
    // Simply push new data point to THIS animal's dataset.
    // Start with empty labels.

    if (!activityChart.data.labels.includes(now)) {
        activityChart.data.labels.push(now);
    }
    dataset.data.push(data.movement);
    activityChart.update();
}

function addLog(source, message, isAlert = false) {
    const logContainer = document.getElementById('alert-log');
    const entry = document.createElement('div');
    entry.className = `log-entry ${isAlert ? 'alert' : ''}`;
    const time = new Date().toLocaleTimeString();
    entry.innerHTML = `<span class="log-time">[${time}]</span> <b>${source}:</b> ${message}`;
    logContainer.prepend(entry);
}

function focusOnAnimal(id) {
    const marker = markers[id];
    if (marker) {
        map.setView(marker.getLatLng(), 18);
        marker.openPopup();
    }
}
