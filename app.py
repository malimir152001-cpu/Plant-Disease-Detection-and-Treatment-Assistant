import os

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
from datetime import datetime, timezone
from io import BytesIO
from threading import Lock
from uuid import uuid4
from flask import Flask, jsonify, render_template, request
from PIL import Image, ImageOps
import database as db
import leaf_guard
from predict import model_files_present, forward, describe, METRICS, LABELS
from gradcam import generate_gradcam, inline
from disease_info import get_disease_info

app = Flask(__name__, static_folder="public/static", static_url_path="/static")
app.config.update(MAX_CONTENT_LENGTH=4_350_000, MAX_FORM_PARTS=5)
lock = Lock()


@app.before_request
def protect():
    if (
        request.method not in ("GET", "HEAD", "OPTIONS")
        and request.headers.get("Sec-Fetch-Site") == "cross-site"
    ):
        return jsonify(
            success=False, message="Please use the PlantCare dashboard."
        ), 403
    if db.URL and request.endpoint in ("home", "history"):
        db.owner()


@app.after_request
def headers(response):
    if request.endpoint != "static":
        response.headers["Cache-Control"] = "private, no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "same-origin"
    return db.set_cookie(response)


@app.get("/")
def home():
    return render_template(
        "index.html", metrics=METRICS, total_classes=len(LABELS), mode=db.MODE
    )


@app.get("/history")
def history():
    return render_template("history.html", mode=db.MODE, limit=db.LIMIT)


@app.get("/evaluation")
def evaluation():
    return render_template("evaluation.html", metrics=METRICS)


def read_image(file):
    with Image.open(file.stream, formats=["JPEG", "PNG", "WEBP"]) as source:
        if source.width * source.height > 25_000_000 or getattr(
            source, "is_animated", False
        ):
            raise ValueError("Unsupported image dimensions or animation")
        source.draft("RGB", (2048, 2048))
        photo = ImageOps.exif_transpose(source).convert("RGB")
        photo.thumbnail((2048, 2048))
        out = BytesIO()
        photo.save(out, format="JPEG", quality=95)
    with Image.open(out) as saved:
        return saved.convert("RGB")


@app.post("/api/upload")
def upload_image():
    file = request.files.get("image")
    if (
        not file
        or "." not in file.filename
        or file.filename.rsplit(".", 1)[1].lower() not in {"jpg", "jpeg", "png", "webp"}
    ):
        return jsonify(success=False, message="Choose a JPG, PNG or WEBP photo."), 400
    if not model_files_present():
        return jsonify(success=False, message="The model files are missing."), 503
    with lock:
        try:
            photo = read_image(file)
        except (ValueError, OSError, SyntaxError, Image.DecompressionBombError):
            return jsonify(
                success=False,
                message="Choose a valid, still image up to 25 megapixels.",
            ), 400
        try:
            accepted = leaf_guard.is_leaf(photo)
        except Exception:
            app.logger.exception("Leaf check unavailable")
            return jsonify(
                success=False, message="Leaf check unavailable. Please try again."
            ), 503
        thumb = photo.copy()
        thumb.thumbnail((112, 112))
        row = dict(
            id=uuid4().hex,
            thumbnail=inline(thumb, "JPEG"),
            created_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        )
        if not accepted:
            row.update(status="Rejected", message=leaf_guard.MESSAGE)
            data = dict(
                success=False,
                prediction_ready=False,
                status="Rejected",
                message=leaf_guard.MESSAGE,
            )
        else:
            try:
                p, features, hidden = forward(photo)
                result = describe(p)
                result.update(get_disease_info(result["class_name"]))
            except Exception:
                app.logger.exception("Disease prediction failed")
                return jsonify(
                    success=False, message="Prediction unavailable. Please try again."
                ), 500
            try:
                cam = generate_gradcam(photo, p, features, hidden)
            except Exception:
                app.logger.exception("Grad-CAM failed")
                cam = None
            row.update(status="Analyzed", **result)
            data = dict(
                success=True,
                prediction_ready=True,
                gradcam=cam,
                **result,
                prediction=result,
                result=result,
                message="Plant analysis completed successfully.",
            )
    try:
        saved = db.store(row)
        data["history_entry"] = saved
        data["history_mode"] = db.MODE
        data["prediction_id" if accepted else "rejection_id"] = saved["id"]
    except Exception:
        app.logger.error("History write failed. Check PostgreSQL connectivity.")
        data["history_warning"] = (
            "History could not be saved. Check the database connection."
        )
    return jsonify(data), 200 if accepted else 422


@app.get("/api/history")
def prediction_history():
    try:
        rows = db.rows()
    except Exception:
        return jsonify(
            success=False,
            message="Could not read history. Check the database connection.",
        ), 503
    ok = [r for r in rows if r["status"] == "Analyzed"]
    return jsonify(
        success=True,
        mode=db.MODE,
        predictions=ok,
        total_predictions=len(ok),
        rejected_uploads=[r for r in rows if r["status"] == "Rejected"],
    )


@app.route("/api/history/<int:prediction_id>", methods=["GET", "DELETE"])
def prediction_details(prediction_id):
    if not db.URL:
        return jsonify(
            success=False, message="Browser history is available on the History page."
        ), 404
    try:
        if request.method == "DELETE":
            if db.remove(prediction_id):
                return jsonify(success=True)
        else:
            for entry in db.rows():
                if entry["id"] == prediction_id:
                    return jsonify(success=True, prediction=entry)
    except Exception:
        return jsonify(success=False, message="History unavailable."), 503
    return jsonify(success=False, message="Record not found."), 404


@app.get("/api/metrics")
def model_metrics():
    return jsonify(
        success=True,
        metrics=METRICS,
        total_classes=len(LABELS),
        test_accuracy=METRICS["test_accuracy"],
        architecture="MobileNetV2",
    )


@app.get("/api/status")
def application_status():
    ready = model_files_present()
    return jsonify(
        application="PlantCare AI",
        history_mode=db.MODE,
        model_files_present=ready,
        architecture="MobileNetV2",
        total_classes=len(LABELS),
        test_accuracy=METRICS["test_accuracy"],
    ), 200 if ready else 503


@app.errorhandler(413)
def too_large(error):
    return jsonify(
        success=False,
        message="Try a smaller photo. Uploads must be under 4 MB after resizing.",
    ), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
