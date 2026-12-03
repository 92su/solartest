from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from werkzeug.utils import secure_filename
from datetime import datetime
import csv, io, os, json

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-demo-secret")
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
SAMPLE_FILE = os.path.join(BASE_DIR, "sample_data", "survey_points.csv")
ALLOWED_EXTENSIONS = {"csv"}

# Demo-only in-memory records. Replace with PostgreSQL/PostGIS for production.
def load_points():
    points = []
    if os.path.exists(SAMPLE_FILE):
        with open(SAMPLE_FILE, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                try:
                    points.append({
                        "point_id": row["point_id"],
                        "township": row["township"],
                        "description": row.get("description", ""),
                        "latitude": float(row["latitude"]),
                        "longitude": float(row["longitude"]),
                        "survey_date": row.get("survey_date", "")
                    })
                except (KeyError, ValueError):
                    continue
    return points

survey_points = load_points()
projects = [
    {"id": "MCDC-2026-001", "name": "Road Boundary Survey (Demo)", "township": "Chanayethazan", "status": "In Progress"},
    {"id": "MCDC-2026-002", "name": "Public Facility Mapping (Demo)", "township": "Aungmyaythazan", "status": "Pending Review"},
    {"id": "MCDC-2026-003", "name": "Drainage Asset Survey (Demo)", "township": "Maha Aungmyay", "status": "Completed"},
]
TOWNSHIPS = [
    "Aungmyaythazan", "Chanayethazan", "Maha Aungmyay",
    "Chanmyathazi", "Pyigyidagun", "Amarapura", "Patheingyi"
]

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def dashboard():
    completed = sum(p["status"] == "Completed" for p in projects)
    pending = sum(p["status"] == "Pending Review" for p in projects)
    return render_template("dashboard.html", points=survey_points, projects=projects,
                           completed=completed, pending=pending, township_count=len(TOWNSHIPS))

@app.route("/map")
def map_view():
    township = request.args.get("township", "")
    visible = [p for p in survey_points if not township or p["township"] == township]
    return render_template("map.html", points=visible, townships=TOWNSHIPS, selected=township)

@app.route("/survey", methods=["GET", "POST"])
def survey():
    global survey_points
    if request.method == "POST":
        if "file" not in request.files:
            flash("CSV ဖိုင်ကို ရွေးချယ်ပါ။", "warning")
            return redirect(url_for("survey"))
        file = request.files["file"]
        if not file.filename:
            flash("ဖိုင်အမည် မရှိပါ။", "warning")
            return redirect(url_for("survey"))
        if not allowed_file(file.filename):
            flash("Demo တွင် CSV ဖိုင်သာ လက်ခံပါသည်။", "danger")
            return redirect(url_for("survey"))
        try:
            content = file.stream.read().decode("utf-8-sig")
            reader = csv.DictReader(io.StringIO(content))
            required = {"point_id", "township", "latitude", "longitude"}
            if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
                raise ValueError("လိုအပ်သော column များ: point_id, township, latitude, longitude")
            added = []
            for row in reader:
                lat, lon = float(row["latitude"]), float(row["longitude"])
                if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                    raise ValueError(f"Coordinate မမှန်ပါ: {row.get('point_id', '')}")
                added.append({
                    "point_id": row["point_id"].strip(),
                    "township": row["township"].strip(),
                    "description": row.get("description", "").strip(),
                    "latitude": lat, "longitude": lon,
                    "survey_date": row.get("survey_date", "").strip()
                })
            survey_points.extend(added)
            flash(f"{len(added)} survey point(s) ထည့်သွင်းပြီးပါပြီ။ (Demo memory ထဲတွင်သာ သိမ်းထားသည်)", "success")
        except Exception as exc:
            flash(f"Upload မအောင်မြင်ပါ: {exc}", "danger")
        return redirect(url_for("survey"))
    return render_template("survey.html", points=survey_points)

@app.route("/projects")
def project_list():
    return render_template("projects.html", projects=projects)

@app.route("/api/points")
def api_points():
    return app.response_class(json.dumps(survey_points), mimetype="application/json")

@app.route("/download/sample")
def download_sample():
    return send_file(SAMPLE_FILE, as_attachment=True, download_name="mcdc_sample_survey_points.csv")

@app.route("/about")
def about():
    return render_template("about.html")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
