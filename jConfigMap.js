const map = L.map('map', { zoomControl: false }).setView([50.11, 8.68], 7);
const base = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    opacity: 0.5,
    className: 'base-muted',
    attribution: '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
}).addTo(map);

// Railway overlay (styles: standard, maxspeed, signals, electrification, gauge)
L.tileLayer('https://tiles.openrailwaymap.org/standard/{z}/{x}/{y}.png', {
    minZoom: 2,
    maxZoom: 19,
    tileSize: 256,
    opacity: 1,
    updateWhenZooming: false,
    keepBuffer: 2,
    attribution: '<a href="https://www.openrailwaymap.org/">OpenRailwayMap</a> (CC-BY-SA 2.0)'
}).addTo(map);

// 1. Zoom
L.control.zoom({ position: 'topleft' }).addTo(map);

// 2. Base-map opacity slider
const control = L.control({ position: 'topright' });
control.onAdd = () => {
    const div = L.DomUtil.create('div', 'base-control');
    div.innerHTML =
	'<label for="op">Opacity OSM Layer</label>' +
	'<input id="op" type="range" min="0.1" max="1" step="0.05" value="0.5">';
    L.DomEvent.disableClickPropagation(div);
    div.querySelector('input').addEventListener('input', e =>
	base.setOpacity(parseFloat(e.target.value)));
    return div;
};
control.addTo(map);


function randomPOIColor() {
    const hue = Math.floor(Math.random() * 360);
    return `hsl(${hue}, 85%, 45%)`;
}


async function loadPOIs() {
    try {
        const response = await fetch("./pois.geojson");

        if (!response.ok) {
            throw new Error("Could not load GeoJSON");
        }

        // Initialize data BEFORE using it
        const data = await response.json();

        console.log("Loaded features:", data.features.length);

        // 1. Display POI markers
        const poiLayer = L.geoJSON(data, {
            onEachFeature: function(feature, layer) {
                const poi = feature.properties;

                layer.bindPopup(`
                    <b>${poi.railway_ref}</b><br>
                    ${poi.fpl_file || ""}<br></br>
                    <a href="${poi.fpl_file}" download>⤓ jTrainGraph</a>
                `);
            }
        }).addTo(map);

        // 2. Group POIs by fpl_file
        const groups = {};

        data.features.forEach(feature => {
            const file = feature.properties.fpl_file;

            if (!file) return;

            if (!groups[file]) {
                groups[file] = [];
            }

            groups[file].push(feature);
        });

        // 3. Create polygons
        Object.entries(groups).forEach(([file, features]) => {

            if (features.length < 3) return;

            const points = turf.featureCollection(features);
            const hull = turf.convex(points);

            if (hull) {
		const color = randomPOIColor();
                L.geoJSON(hull, {
                    style: {
                        color: "#1976cf",
                        weight: 3,
                        fillColor: color,
                        fillOpacity: 0.25
                    }
                }).addTo(map);
            }
        });

        console.log("POI layer and polygons added");

    } catch (error) {
        console.error("Error loading POIs:", error);
    }
}

loadPOIs();
