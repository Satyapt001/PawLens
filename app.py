import json
import os
import uuid

from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from tensorflow.keras.models import load_model
from tensorflow.keras.utils import load_img, img_to_array


# =========================================================
# Configuration
# =========================================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_PATH = os.path.join(
    BASE_DIR,
    "model",
    "cat_dog_mobilenetv2.keras"
)

MODEL_INFO_PATH = os.path.join(
    BASE_DIR,
    "model",
    "model_info.json"
)

UPLOAD_FOLDER = os.path.join(
    BASE_DIR,
    "static",
    "uploads"
)

IMG_SIZE = (224, 224)

ALLOWED_EXTENSIONS = {
    "jpg",
    "jpeg",
    "png",
    "webp",
    "bmp"
}

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


# =========================================================
# Application Setup
# =========================================================

app = Flask(__name__)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# =========================================================
# Load Model
# =========================================================

model = load_model(MODEL_PATH)


# =========================================================
# Load Model Information
# =========================================================

model_info = {
    "model": "MobileNetV2",
    "input_size": "224 × 224",
    "total_parameters": model.count_params()
}

if os.path.exists(MODEL_INFO_PATH):
    try:
        with open(MODEL_INFO_PATH, "r", encoding="utf-8") as file:
            model_info.update(json.load(file))
    except (json.JSONDecodeError, OSError):
        pass


# =========================================================
# Helper Functions
# =========================================================

def allowed_file(filename):
    """Return True if the uploaded file has a supported extension."""

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


def predict_image(image_path):
    """Predict Cat or Dog from an image."""

    image = load_img(
        image_path,
        target_size=IMG_SIZE
    )

    image_array = img_to_array(image)

    # Add batch dimension
    image_array = image_array.reshape(
        (1, IMG_SIZE[0], IMG_SIZE[1], 3)
    )

    # Model prediction
    probability = float(
        model.predict(
            image_array,
            verbose=0
        )[0][0]
    )

    # Binary classification
    if probability >= 0.5:
        prediction = "Dog"
        confidence = probability * 100
    else:
        prediction = "Cat"
        confidence = (1 - probability) * 100

    return prediction, confidence


def create_unique_filename(filename):
    """Create a safe unique filename for uploaded images."""

    original_name = secure_filename(filename)

    extension = os.path.splitext(original_name)[1].lower()

    unique_name = f"{uuid.uuid4().hex}{extension}"

    return unique_name


# =========================================================
# Main Route
# =========================================================

@app.route("/", methods=["GET", "POST"])
def index():

    prediction = None
    confidence = None
    image_path = None
    error = None

    if request.method == "POST":

        # Check whether an image was submitted
        if "image" not in request.files:
            error = "Please select an image."

            return render_template(
                "index.html",
                prediction=prediction,
                confidence=confidence,
                image_path=image_path,
                error=error,
                model_info=model_info
            )

        file = request.files["image"]

        # Empty filename
        if file.filename == "":
            error = "Please select an image."

            return render_template(
                "index.html",
                prediction=prediction,
                confidence=confidence,
                image_path=image_path,
                error=error,
                model_info=model_info
            )

        # Validate extension
        if not allowed_file(file.filename):
            error = (
                "Unsupported image format. "
                "Use JPG, JPEG, PNG, WEBP or BMP."
            )

            return render_template(
                "index.html",
                prediction=prediction,
                confidence=confidence,
                image_path=image_path,
                error=error,
                model_info=model_info
            )

        try:

            # Create unique filename
            filename = create_unique_filename(
                file.filename
            )

            file_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )

            # Save uploaded image
            file.save(file_path)

            # Predict
            prediction, confidence = predict_image(
                file_path
            )

            # IMPORTANT:
            # Use forward slashes for browser URLs
            image_path = f"uploads/{filename}"

        except Exception as exception:

            error = (
                "Unable to process the image. "
                "Please try another image."
            )

            print(
                f"Prediction error: {exception}"
            )

    return render_template(
        "index.html",
        prediction=prediction,
        confidence=confidence,
        image_path=image_path,
        error=error,
        model_info=model_info
    )


# =========================================================
# File Size Error
# =========================================================

@app.errorhandler(413)
def file_too_large(error):

    return render_template(
        "index.html",
        error="Image is too large. Maximum size is 10 MB.",
        prediction=None,
        confidence=None,
        image_path=None,
        model_info=model_info
    ), 413


# =========================================================
# Application Entry Point
# =========================================================

if __name__ == "__main__":

    port = int(
        os.environ.get(
            "PORT",
            5000
        )
    )

    app.run(
        host="0.0.0.0",
        port=port,
        debug=False
    )