# AI Image Classification Web App

A beginner-friendly Flask web application that uses a pretrained ResNet18 model to classify uploaded images. It displays the top three ImageNet predictions and their scores.

## Features
- Upload JPG, JPEG, PNG, or WEBP images
- Pretrained ResNet18 model from Torchvision
- Displays top 3 predicted categories
- Responsive browser interface
- 10 MB upload limit

## Run locally

Use Python 3.11 (recommended). Open a terminal in this folder:

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:
```cmd
.venv\Scripts\activate.bat
```

Install dependencies:
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Start the app:
```bash
python app.py
```

Open http://127.0.0.1:5000

The first run downloads the ResNet18 pretrained weights. An internet connection is required. The downloaded model is then cached by Torch.

## Deploy on Render

1. Extract this ZIP file.
2. Upload the extracted project to a GitHub repository.
3. Sign in to Render and choose **New + → Web Service**.
4. Connect the GitHub repository.
5. Render should detect `render.yaml`. If it asks, use:
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn app:app --workers 1 --threads 4 --timeout 120`
6. Deploy and wait for the build to finish.
7. Open the Render URL.

The first deployment downloads the pretrained model weights, so it can take longer and needs outbound internet access. Free hosting may sleep when idle and may have memory or build-time limits. If the service runs out of memory, use a paid instance with more RAM or a smaller model.

## Important notes
- This is a demonstration project, not a production-grade image analysis service.
- Uploaded files are saved in `static/uploads`. On free/ephemeral hosting, files may be removed when the service restarts or redeploys.
- Do not upload private or sensitive images.
- The model predicts among ImageNet's 1,000 categories. It may not recognize every object or provide a correct label.
- `image_classification.py` from the earlier command-line exercise is not needed by this web app; `app.py` is the web application entry point.
