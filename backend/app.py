from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

import os
import uuid

from preprocessing import validate_image
from inference import run_inference


# ============================================================
# FLASK APPLICATION
# ============================================================

from pathlib import Path

FRONTEND_DIR = (
    Path(__file__).resolve().parent.parent / "frontend"
)

app = Flask(
    __name__,
    static_folder=str(FRONTEND_DIR),
    static_url_path=""
)

CORS(app)


# ============================================================
# DIRECTORIES
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "uploads"
)

RESULT_FOLDER = os.path.join(
    BASE_DIR,
    "results"
)

os.makedirs(
    UPLOAD_FOLDER,
    exist_ok=True
)

os.makedirs(
    RESULT_FOLDER,
    exist_ok=True
)


# ============================================================
# HOME
# ============================================================

@app.route("/")
def home():
    return app.send_static_file("index.html")


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health")
def health():

    return jsonify({
        "status": "healthy",
        "model_loaded": True,
        "message": "AI inference backend is ready"
    })


# ============================================================
# SERVE ORIGINAL UPLOADED IMAGES
# ============================================================

@app.route("/uploads/<path:filename>")
def serve_upload(filename):

    return send_from_directory(
        UPLOAD_FOLDER,
        filename
    )


# ============================================================
# SERVE RESULT IMAGES
# ============================================================

@app.route("/results/<path:filename>")
def serve_result(filename):

    return send_from_directory(
        RESULT_FOLDER,
        filename
    )


# ============================================================
# PREDICTION API
# ============================================================

@app.route("/predict", methods=["POST"])
def predict():

    # --------------------------------------------------------
    # CHECK IMAGE
    # --------------------------------------------------------

    if "image" not in request.files:

        return jsonify({
            "success": False,
            "error": "No image uploaded"
        }), 400


    image = request.files["image"]


    if image.filename == "":

        return jsonify({
            "success": False,
            "error": "No image selected"
        }), 400


    # --------------------------------------------------------
    # CREATE UNIQUE FILE ID
    # --------------------------------------------------------

    file_id = str(uuid.uuid4())


    original_name = image.filename


    extension = os.path.splitext(
        original_name
    )[1].lower()


    # --------------------------------------------------------
    # VALID IMAGE EXTENSIONS
    # --------------------------------------------------------

    allowed_extensions = [
        ".jpg",
        ".jpeg",
        ".png",
        ".bmp",
        ".webp"
    ]


    if extension not in allowed_extensions:

        return jsonify({
            "success": False,
            "error": "Unsupported image format"
        }), 400


    # --------------------------------------------------------
    # SAVE ORIGINAL IMAGE
    # --------------------------------------------------------

    filename = (
        file_id +
        extension
    )


    image_path = os.path.join(
        UPLOAD_FOLDER,
        filename
    )


    image.save(
        image_path
    )


    # --------------------------------------------------------
    # VALIDATE IMAGE
    # --------------------------------------------------------

    validation = validate_image(
        image_path
    )


    if not validation["valid"]:

        return jsonify({
            "success": False,
            "error": validation["error"]
        }), 400


    # --------------------------------------------------------
    # RUN REAL MODEL
    # --------------------------------------------------------

    try:

        result = run_inference(
            image_path,
            RESULT_FOLDER,
            file_id
        )

    except Exception as error:

        print(
            "Inference error:",
            error
        )

        return jsonify({
            "success": False,
            "error": str(error)
        }), 500


    # --------------------------------------------------------
    # ADD ORIGINAL IMAGE URL
    # --------------------------------------------------------

    result["original_image"] = (
        "/uploads/" +
        filename
    )


    result["original_filename"] = (
        original_name
    )


    # --------------------------------------------------------
    # RETURN RESPONSE
    # --------------------------------------------------------

    return jsonify({
        "success": True,
        "file_id": file_id,
        "result": result
    })


# ============================================================
# START SERVER
# ============================================================

if __name__ == "__main__":

    print()

    print(
        "========================================"
    )

    print(
        "VEGETABLE PHENOTYPING AI BACKEND"
    )

    print(
        "========================================"
    )

    print(
        "Server: http://127.0.0.1:5000"
    )

    print(
        "Model: MobileTinyUNet"
    )

    print(
        "Original images: /uploads/"
    )

    print(
        "Results: /results/"
    )

    print(
        "========================================"
    )

    print()


    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )