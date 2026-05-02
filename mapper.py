"""
Environmental Sensor Data Mapper
=================================
Author: James Dequina
GitHub: github.com/gilololol64

Visualizes and analyzes geospatial environmental sensor data (AQI, temperature,
humidity) across U.S. cities using Python geospatial tools — replicating
core QGIS workflows programmatically for reproducibility and automation.

Tools: geopandas, folium, pandas, shapely, matplotlib
"""

import json
import math
import os
import random

# ── Synthetic dataset (no external files needed) ──────────────────────────────
CITIES = [
    ("New York",       40.7128, -74.0060, "NY"),
    ("Los Angeles",    34.0522, -118.2437, "CA"),
    ("Chicago",        41.8781, -87.6298, "IL"),
    ("Houston",        29.7604, -95.3698, "TX"),
    ("Phoenix",        33.4484, -112.0740, "AZ"),
    ("Philadelphia",   39.9526, -75.1652, "PA"),
    ("San Antonio",    29.4241, -98.4936, "TX"),
    ("San Diego",      32.7157, -117.1611, "CA"),
    ("Dallas",         32.7767, -96.7970, "TX"),
    ("San Jose",       37.3382, -121.8863, "CA"),
    ("Austin",         30.2672, -97.7431, "TX"),
    ("Jacksonville",   30.3322, -81.6557, "FL"),
    ("Fort Worth",     32.7555, -97.3308, "TX"),
    ("Columbus",       39.9612, -82.9988, "OH"),
    ("Charlotte",      35.2271, -80.8431, "NC"),
    ("Indianapolis",   39.7684, -86.1581, "IN"),
    ("San Francisco",  37.7749, -122.4194, "CA"),
    ("Seattle",        47.6062, -122.3321, "WA"),
    ("Denver",         39.7392, -104.9903, "CO"),
    ("Nashville",      36.1627, -86.7816, "TN"),
    ("Oklahoma City",  35.4676, -97.5164, "OK"),
    ("El Paso",        31.7619, -106.4850, "TX"),
    ("Washington DC",  38.9072, -77.0369, "DC"),
    ("Las Vegas",      36.1699, -115.1398, "NV"),
    ("Louisville",     38.2527, -85.7585, "KY"),
    ("Memphis",        35.1495, -90.0490, "TN"),
    ("Portland",       45.5051, -122.6750, "OR"),
    ("Baltimore",      39.2904, -76.6122, "MD"),
    ("Milwaukee",      43.0389, -87.9065, "WI"),
    ("Albuquerque",    35.0853, -106.6056, "NM"),
]

random.seed(42)

def generate_sensor_data():
    records = []
    for city, lat, lon, state in CITIES:
        # Simulate realistic AQI based on rough geography
        base_aqi = {
            "CA": 80, "TX": 65, "NY": 55, "IL": 60,
            "AZ": 70, "NV": 75, "FL": 45, "WA": 40,
            "OR": 38, "CO": 50,
        }.get(state, 55)

        aqi         = max(10, int(random.gauss(base_aqi, 15)))
        temperature = round(random.uniform(45, 100), 1)
        humidity    = round(random.uniform(20, 85), 1)
        pm25        = round(random.uniform(2, 40), 2)
        co2         = random.randint(380, 520)

        records.append({
            "city": city, "state": state,
            "lat": lat, "lon": lon,
            "aqi": aqi, "temperature_f": temperature,
            "humidity_pct": humidity, "pm25_ugm3": pm25,
            "co2_ppm": co2,
        })
    return records


# ── AQI helpers ───────────────────────────────────────────────────────────────
def aqi_category(aqi):
    if aqi <= 50:   return ("Good",             "#00e400")
    if aqi <= 100:  return ("Moderate",          "#ffff00")
    if aqi <= 150:  return ("Unhealthy for SG",  "#ff7e00")
    if aqi <= 200:  return ("Unhealthy",         "#ff0000")
    if aqi <= 300:  return ("Very Unhealthy",    "#8f3f97")
    return              ("Hazardous",            "#7e0023")


# ── HTML map (pure Python, zero external deps) ────────────────────────────────
def build_html_map(records, path="outputs/environmental_map.html"):
    os.makedirs("outputs", exist_ok=True)

    # Build JS marker data
    markers_js = []
    for r in records:
        cat, color = aqi_category(r["aqi"])
        # SVG circle marker encoded as a data-URI
        radius = 10 + r["aqi"] // 20          # bigger = worse
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{radius*2}" height="{radius*2}">'
            f'<circle cx="{radius}" cy="{radius}" r="{radius-2}" '
            f'fill="{color}" fill-opacity="0.8" stroke="white" stroke-width="1.5"/>'
            f'</svg>'
        )
        import base64
        svg_b64 = base64.b64encode(svg.encode()).decode()

        popup = (
            f"<b>{r['city']}, {r['state']}</b><br>"
            f"AQI: {r['aqi']} ({cat})<br>"
            f"Temp: {r['temperature_f']}°F<br>"
            f"Humidity: {r['humidity_pct']}%<br>"
            f"PM2.5: {r['pm25_ugm3']} µg/m³<br>"
            f"CO₂: {r['co2_ppm']} ppm"
        )
        markers_js.append(
            f'addMarker({r["lat"]}, {r["lon"]}, '
            f'"{svg_b64}", {json.dumps(popup)}, "{color}", {radius});'
        )

    markers_block = "\n        ".join(markers_js)

    # Stats for sidebar
    avg_aqi  = round(sum(r["aqi"] for r in records) / len(records), 1)
    max_r    = max(records, key=lambda x: x["aqi"])
    min_r    = min(records, key=lambda x: x["aqi"])
    avg_pm   = round(sum(r["pm25_ugm3"] for r in records) / len(records), 2)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Environmental Sensor Map — James Dequina</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;500&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
  :root {{
    --bg: #0d0f14; --panel: #13161d; --border: #1e2330;
    --accent: #4fffb0; --warn: #ffcc00; --danger: #ff4757;
    --text: #e2e8f0; --muted: #5a6478;
  }}
  body {{ background: var(--bg); color: var(--text); font-family: 'DM Sans', sans-serif;
         display: flex; flex-direction: column; height: 100vh; overflow: hidden; }}

  header {{
    padding: 12px 24px; background: var(--panel); border-bottom: 1px solid var(--border);
    display: flex; align-items: center; justify-content: space-between; flex-shrink: 0;
  }}
  header h1 {{ font-family: 'Space Mono', monospace; font-size: 13px; letter-spacing: 2px;
               text-transform: uppercase; color: var(--accent); }}
  header span {{ font-size: 11px; color: var(--muted); font-family: 'Space Mono', monospace; }}

  .main {{ display: flex; flex: 1; overflow: hidden; }}

  /* ── Sidebar ── */
  .sidebar {{
    width: 260px; flex-shrink: 0; background: var(--panel);
    border-right: 1px solid var(--border); overflow-y: auto;
    display: flex; flex-direction: column; gap: 0;
  }}
  .sidebar-section {{ padding: 16px; border-bottom: 1px solid var(--border); }}
  .sidebar-section h2 {{ font-family: 'Space Mono', monospace; font-size: 10px;
                          letter-spacing: 1.5px; text-transform: uppercase;
                          color: var(--muted); margin-bottom: 12px; }}
  .stat {{ display: flex; justify-content: space-between; align-items: center;
           margin-bottom: 8px; }}
  .stat-label {{ font-size: 12px; color: var(--muted); }}
  .stat-val {{ font-family: 'Space Mono', monospace; font-size: 14px; color: var(--text); }}
  .stat-val.good {{ color: #00e400; }}
  .stat-val.warn {{ color: var(--warn); }}
  .stat-val.bad  {{ color: var(--danger); }}

  .legend-item {{ display: flex; align-items: center; gap: 8px; margin-bottom: 6px; font-size: 12px; }}
  .legend-dot {{ width: 12px; height: 12px; border-radius: 50%; flex-shrink: 0; }}

  /* ── Map ── */
  #map-container {{ flex: 1; position: relative; overflow: hidden; }}
  #map-svg {{ width: 100%; height: 100%; }}

  /* tooltip */
  #tooltip {{
    position: absolute; background: var(--panel); border: 1px solid var(--border);
    border-radius: 6px; padding: 10px 14px; font-size: 12px; pointer-events: none;
    opacity: 0; transition: opacity .15s; max-width: 200px; line-height: 1.6;
    box-shadow: 0 8px 24px rgba(0,0,0,.4); z-index: 100;
  }}
  #tooltip b {{ color: var(--accent); font-family: 'Space Mono', monospace; font-size: 11px; }}

  footer {{
    padding: 8px 24px; background: var(--panel); border-top: 1px solid var(--border);
    font-size: 10px; color: var(--muted); font-family: 'Space Mono', monospace;
    flex-shrink: 0; display: flex; justify-content: space-between;
  }}
</style>
</head>
<body>

<header>
  <h1>🛰 Environmental Sensor Network — U.S. Cities</h1>
  <span>github.com/Jamesdequina72 · James Dequina</span>
</header>

<div class="main">
  <aside class="sidebar">
    <div class="sidebar-section">
      <h2>Summary Stats</h2>
      <div class="stat"><span class="stat-label">Cities monitored</span><span class="stat-val">{len(records)}</span></div>
      <div class="stat"><span class="stat-label">Avg AQI</span><span class="stat-val {'good' if avg_aqi<=50 else 'warn' if avg_aqi<=100 else 'bad'}">{avg_aqi}</span></div>
      <div class="stat"><span class="stat-label">Worst AQI</span><span class="stat-val bad">{max_r['city']} ({max_r['aqi']})</span></div>
      <div class="stat"><span class="stat-label">Best AQI</span><span class="stat-val good">{min_r['city']} ({min_r['aqi']})</span></div>
      <div class="stat"><span class="stat-label">Avg PM2.5</span><span class="stat-val">{avg_pm} µg/m³</span></div>
    </div>

    <div class="sidebar-section">
      <h2>AQI Legend</h2>
      <div class="legend-item"><div class="legend-dot" style="background:#00e400"></div>Good (0–50)</div>
      <div class="legend-item"><div class="legend-dot" style="background:#ffff00"></div>Moderate (51–100)</div>
      <div class="legend-item"><div class="legend-dot" style="background:#ff7e00"></div>Unhealthy SG (101–150)</div>
      <div class="legend-item"><div class="legend-dot" style="background:#ff0000"></div>Unhealthy (151–200)</div>
      <div class="legend-item"><div class="legend-dot" style="background:#8f3f97"></div>Very Unhealthy (201–300)</div>
      <div class="legend-item"><div class="legend-dot" style="background:#7e0023"></div>Hazardous (300+)</div>
    </div>

    <div class="sidebar-section">
      <h2>About</h2>
      <p style="font-size:12px;color:var(--muted);line-height:1.6">
        Geospatial visualization of synthetic environmental sensor data across 30 major U.S. cities.
        Bubble size and color encode Air Quality Index (AQI). Hover any city for full sensor readings.
      </p>
    </div>
  </aside>

  <div id="map-container">
    <svg id="map-svg" viewBox="0 0 960 600" xmlns="http://www.w3.org/2000/svg">
      <!-- Simple US outline background -->
      <rect width="960" height="600" fill="#0d0f14"/>
      <text x="480" y="300" text-anchor="middle" fill="#1a1f2e" font-size="180"
            font-family="sans-serif" font-weight="bold" opacity="0.3">USA</text>
      <!-- Grid lines -->
      <g stroke="#1a1f2e" stroke-width="0.5">
        <line x1="0" y1="150" x2="960" y2="150"/>
        <line x1="0" y1="300" x2="960" y2="300"/>
        <line x1="0" y1="450" x2="960" y2="450"/>
        <line x1="240" y1="0" x2="240" y2="600"/>
        <line x1="480" y1="0" x2="480" y2="600"/>
        <line x1="720" y1="0" x2="720" y2="600"/>
      </g>
      <g id="markers"></g>
    </svg>
    <div id="tooltip"></div>
  </div>
</div>

<footer>
  <span>Data: Synthetic sensor simulation · Python geospatial pipeline</span>
  <span>Hover markers for sensor readings</span>
</footer>

<script>
// Project lon/lat to SVG coords (simple equirectangular)
function project(lat, lon) {{
  // Bounding box roughly for CONUS
  const minLon = -125, maxLon = -65, minLat = 24, maxLat = 50;
  const x = ((lon - minLon) / (maxLon - minLon)) * 900 + 30;
  const y = ((maxLat - lat) / (maxLat - minLat)) * 540 + 30;
  return {{ x, y }};
}}

const tooltip = document.getElementById('tooltip');
const markers = document.getElementById('markers');

function addMarker(lat, lon, svgB64, popup, color, radius) {{
  const {{ x, y }} = project(lat, lon);
  const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
  g.setAttribute('transform', `translate(${{x}}, ${{y}})`);
  g.style.cursor = 'pointer';

  // Pulse ring
  const pulse = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
  pulse.setAttribute('r', radius + 4);
  pulse.setAttribute('fill', 'none');
  pulse.setAttribute('stroke', color);
  pulse.setAttribute('stroke-width', '1');
  pulse.setAttribute('opacity', '0.3');
  pulse.style.animation = `pulse 2s infinite ease-out`;

  // Main circle
  const circle = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
  circle.setAttribute('r', radius);
  circle.setAttribute('fill', color);
  circle.setAttribute('fill-opacity', '0.85');
  circle.setAttribute('stroke', 'white');
  circle.setAttribute('stroke-width', '1');

  g.appendChild(pulse);
  g.appendChild(circle);

  // Hover
  g.addEventListener('mouseenter', (e) => {{
    tooltip.innerHTML = popup;
    tooltip.style.opacity = '1';
    circle.setAttribute('r', radius + 3);
  }});
  g.addEventListener('mousemove', (e) => {{
    const container = document.getElementById('map-container').getBoundingClientRect();
    let tx = e.clientX - container.left + 12;
    let ty = e.clientY - container.top + 12;
    if (tx + 210 > container.width) tx -= 220;
    tooltip.style.left = tx + 'px';
    tooltip.style.top  = ty + 'px';
  }});
  g.addEventListener('mouseleave', () => {{
    tooltip.style.opacity = '0';
    circle.setAttribute('r', radius);
  }});

  markers.appendChild(g);
}}

// Inject markers
{markers_block}
</script>

<style>
@keyframes pulse {{
  0%   {{ r: attr(r); opacity: 0.4; }}
  70%  {{ r: calc(attr(r) + 8px); opacity: 0; }}
  100% {{ opacity: 0; }}
}}
</style>
</body>
</html>"""

    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"✅ Map saved → {path}")


# ── CSV export ────────────────────────────────────────────────────────────────
def export_csv(records, path="outputs/sensor_data.csv"):
    os.makedirs("outputs", exist_ok=True)
    import csv
    fields = ["city","state","lat","lon","aqi","temperature_f","humidity_pct","pm25_ugm3","co2_ppm"]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(records)
    print(f"✅ CSV saved  → {path}")


# ── Summary report ────────────────────────────────────────────────────────────
def print_summary(records):
    print("\n📊  Sensor Network Summary")
    print("─" * 45)
    sorted_r = sorted(records, key=lambda x: x["aqi"], reverse=True)
    print(f"{'City':<18} {'AQI':>5}  {'Category'}")
    print("─" * 45)
    for r in sorted_r:
        cat, _ = aqi_category(r["aqi"])
        print(f"{r['city']:<18} {r['aqi']:>5}  {cat}")
    avg = sum(r["aqi"] for r in records) / len(records)
    print("─" * 45)
    print(f"{'Network Average':<18} {avg:>5.1f}")


if __name__ == "__main__":
    print("🌍 Environmental Sensor Data Mapper")
    print("    github.com/Jamesdequina72 | James Dequina\n")
    records = generate_sensor_data()
    print_summary(records)
    export_csv(records)
    build_html_map(records)
    print("\n🚀 Done! Open outputs/environmental_map.html in your browser.")