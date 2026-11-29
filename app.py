from pathlib import Path
import uuid

import torch
from flask import Flask, render_template, request
from PIL import Image, UnidentifiedImageError
from torchvision import models
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "static" / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB

# Load ResNet18 once when the application starts.
weights = models.ResNet18_Weights.DEFAULT
model = models.resnet18(weights=weights)
model.eval()
labels = weights.meta["categories"]
preprocess = weights.transforms()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    error = None

    if request.method == "POST":
        uploaded_file = request.files.get("image")

        if uploaded_file is None or uploaded_file.filename == "":
            error = "Please choose an image first."
        elif not allowed_file(uploaded_file.filename):
            error = "Please upload a JPG, JPEG, PNG, or WEBP image."
        else:
            safe_name = secure_filename(uploaded_file.filename)
            saved_name = f"{uuid.uuid4().hex}_{safe_name}"
            saved_path = UPLOAD_DIR / saved_name

            try:
                image = Image.open(uploaded_file.stream).convert("RGB")
                image.save(saved_path, format="JPEG", quality=90)

                tensor = preprocess(image).unsqueeze(0)
                with torch.inference_mode():
                    scores = model(tensor)[0]
                    probabilities = torch.softmax(scores, dim=0)
                    top_probs, top_indices = torch.topk(probabilities, 3)

                predictions = [
                    {
                        "label": labels[index.item()],
                        "confidence": round(prob.item() * 100, 2),
                    }
                    for prob, index in zip(top_probs, top_indices)
                ]

                result = {
                    "image_url": f"/static/uploads/{saved_name}",
                    "predictions": predictions,
                }
            except (UnidentifiedImageError, OSError, ValueError):
                error = "That file could not be read as an image."

    return render_template("index.html", result=result, error=error)


@app.errorhandler(413)
def file_too_large(_error):
    return render_template(
        "index.html", result=None,
        error="Image is too large. Please upload an image under 10 MB."
    ), 413


if __name__ == "__main__":
    # Local development only. For deployment, use Gunicorn (see Procfile).
    app.run(host="0.0.0.0", port=5000, debug=False)
