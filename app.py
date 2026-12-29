import io
import uuid
from datetime import datetime

from flask import Flask, abort, jsonify, redirect, render_template, request, send_file, send_from_directory
from PIL import Image

import config
import storage
from ai.pipeline import Pipeline
from ai.preprocessing import crop_object, load_image
from ai.visualization import render_result

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
config.UPLOAD_DIR.mkdir(exist_ok=True)
storage.init()
pipeline = Pipeline()  # load both trained models once at startup


def find(inspection_id):
    return storage.get(inspection_id) or abort(404)


# ---------- Pages ----------
@app.get("/")
def home():
    return redirect("/new")


@app.get("/new")
def new_inspection():
    return render_template("new.html", page="new", title="New Inspection")


@app.get("/history")
def history():
    last = storage.latest_id()
    if last:
        return redirect(f"/inspection/{last}")
    return render_template("message.html", page="history", title="Inspection History",
                           message="No inspections yet")


@app.get("/inspection/<int:inspection_id>")
def results(inspection_id):
    find(inspection_id)
    return render_template("results.html", page="history", title="Inspection Results",
                           inspection_id=inspection_id)


@app.get("/<any(dashboard, analytics, settings):name>")
def coming_soon(name):
    return render_template("message.html", page=name, title=name.title(), message="Coming Soon")


# ---------- API ----------
@app.post("/api/inspection/analyze")
def analyze():
    file = request.files.get("image")
    if not file:
        return jsonify(error="No image was sent"), 400
    try:
        image = load_image(file.stream)
    except ValueError as error:
        return jsonify(error=str(error)), 400

    filename = f"{uuid.uuid4().hex}.png"
    image.save(config.UPLOAD_DIR / filename)
    try:
        objects = pipeline.run(image)
    except Exception:
        app.logger.exception("Analysis failed")
        return jsonify(error="Analysis failed, please retry"), 500

    data = {
        "created_at": datetime.now().strftime("%m/%d/%Y %H:%M"),
        "image": filename,
        "width": image.width,
        "height": image.height,
        "objects": objects,
        "decision": None,
    }
    inspection_id = storage.create(data)
    return jsonify(inspection_id=inspection_id, **data), 201


@app.get("/api/inspection/<int:inspection_id>")
def get_inspection(inspection_id):
    return jsonify(find(inspection_id))


@app.get("/api/inspection/<int:inspection_id>/image")
def get_image(inspection_id):
    return send_from_directory(config.UPLOAD_DIR, find(inspection_id)["image"])


@app.get("/api/inspection/<int:inspection_id>/crop/<int:object_id>")
def get_crop(inspection_id, object_id):
    data = find(inspection_id)
    obj = next((o for o in data["objects"] if o["object_id"] == object_id), None) or abort(404)
    with Image.open(config.UPLOAD_DIR / data["image"]) as image:
        buffer = io.BytesIO()
        crop_object(image, obj["bbox"]).save(buffer, "PNG")
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png")


@app.get("/api/inspection/<int:inspection_id>/report.png")
def get_report_image(inspection_id):
    data = find(inspection_id)
    reviews = (data["decision"] or {}).get("objects")
    with Image.open(config.UPLOAD_DIR / data["image"]) as image:
        buffer = io.BytesIO()
        render_result(image, data["objects"], reviews).save(buffer, "PNG")
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png", as_attachment=True,
                     download_name=f"BG-{inspection_id}.png")


@app.post("/api/inspection/<int:inspection_id>/decision")
def save_decision(inspection_id):
    data = find(inspection_id)
    body = request.get_json(silent=True) or {}
    if body.get("decision") not in ("safe", "manual_review", "security_alert"):
        return jsonify(error="Invalid decision"), 400
    reviews = body.get("objects") or {}
    ids = {str(o["object_id"]) for o in data["objects"]}
    if not isinstance(reviews, dict):
        return jsonify(error="Invalid object reviews"), 400
    for key, review in reviews.items():
        if (key not in ids or not isinstance(review, dict)
                or review.get("action") not in ("confirm", "correct", "reject")
                or (review["action"] == "correct" and review.get("class_name") not in config.CLASSES)):
            return jsonify(error="Invalid object reviews"), 400
    data["decision"] = {"value": body["decision"], "objects": reviews,
                        "time": datetime.now().isoformat(timespec="seconds")}
    storage.update(inspection_id, data)
    return jsonify(data["decision"])


@app.context_processor
def inject_classes():
    return {"classes": config.CLASSES,
            "ui_config": {"colors": config.COLORS, "status": config.STATUS}}


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Image is larger than 20 MB"), 413


if __name__ == "__main__":
    app.run(debug=False)
