# MCDC Web GIS – Flask Demo

A starter demonstration app for Mandalay City Development Committee (MCDC).
Includes a dashboard, interactive Mandalay map, sample DGPS survey points,
township filtering, CSV upload and a sample project list.

## 1. Requirements
- Python 3.10+
- macOS, Windows or Linux

## 2. Run locally

```bash
cd MCDC_WebGIS_Flask_Demo
python3 -m venv venv
source venv/bin/activate       # macOS/Linux
# On Windows: venv\\Scripts\\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## 3. CSV format

Required columns:
`point_id,township,latitude,longitude`

Optional columns:
`description,survey_date`

A sample CSV is in `sample_data/survey_points.csv`. Use the **Download Sample CSV**
button on the Survey page as a template.

## 4. Pages
- `/` – Management dashboard
- `/map` – Interactive map with township filter
- `/survey` – Survey point list and CSV upload
- `/projects` – Demo survey project list

## Important limitations
- This is a demonstration only. Uploaded points are held in application memory
  and will be lost when the server restarts.
- Demo project records are hard-coded.
- The map uses OpenStreetMap tiles and therefore requires internet access.
- No real MCDC data, authentication, authorization, audit trail or database is
  configured.
- Do not upload confidential or operational government data to this demo.

## Suggested production upgrades
1. PostgreSQL + PostGIS as the authoritative spatial database.
2. Login with role-based access (Administrator, Regional Officer, Township Officer, Reviewer).
3. GeoServer for OGC map services (WMS/WFS/WMTS).
4. Secure file validation and controlled import pipeline for CSV, GeoJSON and Shapefile.
5. HTTPS, VPN/firewall, audit logging, automated backup and restore testing.
6. Review the official MCDC boundary dataset and coordinate reference system
   before loading real spatial data.
