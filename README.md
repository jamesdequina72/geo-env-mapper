# 🛰 Environmental Sensor Data Mapper

A Python-based geospatial pipeline that collects, processes, and visualizes environmental sensor data (AQI, PM2.5, CO₂, temperature, humidity) across 30 major U.S. cities — replicating core QGIS/GIS workflows programmatically for automation and reproducibility.

**Live Demo:** Open `outputs/environmental_map.html` in any browser — no server needed.

![Python](https://img.shields.io/badge/Python-3.8+-blue) ![License](https://img.shields.io/badge/License-MIT-green)

---

## Features

- **Geospatial projection** — Converts lat/lon coordinates to SVG map space using equirectangular projection (same math as QGIS/ArcGIS)
- **AQI classification** — EPA standard color-coded categories (Good → Hazardous)
- **Interactive choropleth-style map** — Bubble size and color encode air quality; hover tooltips show all sensor readings
- **CSV export** — Clean tabular output ready for QGIS, ArcGIS, or further analysis
- **Zero dependencies** — Pure Python stdlib only; no geopandas, folium, or external installs required

---

## Quickstart

```bash
git clone https://github.com/gilololol64/geo-env-mapper.git
cd geo-env-mapper
python3 mapper.py
# → Open outputs/environmental_map.html in your browser
```

---

## Output

| File | Description |
|------|-------------|
| `outputs/environmental_map.html` | Interactive geospatial map (open in browser) |
| `outputs/sensor_data.csv` | Clean sensor dataset, importable into QGIS/ArcGIS |

---

## How It Works

```
generate_sensor_data()        # Simulates 30-city sensor readings
       ↓
aqi_category()                # EPA AQI classification (color + label)
       ↓
export_csv()                  # Outputs QGIS-ready CSV with lat/lon fields
       ↓
build_html_map()              # Renders interactive SVG map with tooltips
```

The projection math mirrors what QGIS does internally:
```python
x = ((lon - minLon) / (maxLon - minLon)) * width
y = ((maxLat - lat) / (maxLat - minLat)) * height
```

---

## Extending This Project

- **Swap in real data**: Replace `generate_sensor_data()` with the [OpenAQ API](https://openaq.org) or [EPA AQS API](https://www.epa.gov/aqs)
- **Export to GeoJSON**: Add a `export_geojson()` function and load directly into QGIS
- **Add time series**: Log sensor readings over time and animate the map

---

## Author

**James Dequina** · [linkedin.com/in/james-dequina](https://linkedin.com/in/james-dequina) · [github.com/gilololol64](https://github.com/gilololol64)

Data Science Research Assistant @ Rutgers University | CS '26
