# STOMASPOT

STOMASPOT is a React and FastAPI web application for counting stomata in microscopy images with the final seed-0 YOLO11s-seg model. It returns an annotated image, an editable detection count, a count report, and a complete chat-style summary. Batches of up to 30 images produce downloadable annotated-image and count-report archives.

New analyses default to confidence 0.40 and NMS IoU 0.70, with 1280 square input and max_det=1000. Controls remain editable; changed settings do not reproduce the locked research evaluation. `/api/health` reports the active checkpoint SHA-256. The final checkpoint fingerprint is dfebde0bfc5031c18087cf4dabdb1dcb47a172d0c47a4b3da21ae0dcf17d051e. This model prioritizes recall and still needs manual review. Independent external validation remains pending.

AI-generated explanations are optional. When no AI API key is configured, the application still performs inference and returns a deterministic count summary, annotated image, and count report.

## Repository contents

```text
stomaspot/
|-- Data_70_15_15/
|   |-- images/           # train 350, val 75, test 75
|   |-- labels/           # matching YOLO segmentation labels
|   |-- data.yaml
|   |-- split_manifest.csv
|   |-- verification.json
|   `-- README.md
|-- models/
|   |-- yolo11s_stomata_seed0/ # deployed in the web app
|   |-- yolo11n_stomata_seed0/
|   |-- yolov8n_stomata_seed0/
|   `-- yolov8s_stomata_seed0/
|-- evaluation/           # seed-0 internal-test results and method
|-- web-tool/
|   |-- backend/
|   `-- frontend/
|-- .env.example
|-- Dockerfile
`-- README.md
```

All four models were trained from pretrained base weights on the same split, with seed 0, 300 epochs, 1280 input size and batch size 4 (Ultralytics 8.4.174). The web application uses the YOLO11s weight by default. Each model folder holds `weights/best.pt`, the training settings, per-epoch results, plots and a provenance file. Models from the earlier split remain available in the Git history.

## Dataset

`Data_70_15_15` holds 500 images and 500 label files, split by species into 350 training, 75 validation and 75 test images (split seed 42). All labels are one class, stomata. The images are the same as in the earlier release. 12 label files differ from it: 11 that were empty there now have annotations, and one changed from 33 polygons to 32. Dataset images are stored with Git LFS, and generated Ultralytics `.cache` files are excluded. See [`Data_70_15_15/README.md`](Data_70_15_15/README.md) for per-species counts.

## Requirements for Windows

Install these tools before starting:

1. [Git for Windows](https://git-scm.com/download/win)
2. [Git LFS](https://git-lfs.com/)
3. [Python 3.10 or 3.11](https://www.python.org/downloads/windows/)
4. [Node.js 20 LTS](https://nodejs.org/)

During Python installation, enable **Add Python to PATH**.

Confirm the installations in PowerShell:

```powershell
git --version
git lfs version
py --version
node --version
npm --version
```

## 1. Download the repository

```powershell
cd $HOME\Downloads
git clone https://github.com/Guruchandar360/stomaspot.git
cd stomaspot
git lfs install
git lfs pull
```

Confirm that the default inference weight exists:

```powershell
Get-Item .\models\yolo11s_stomata_seed0\weights\best.pt
```

The file should be approximately 20 MB. If it is only a few bytes or contains text beginning with `version https://git-lfs`, run `git lfs pull` again.

## 2. Configure the application

Create the local backend environment file:

```powershell
Copy-Item .env.example .env
```

The app works without an AI key. For AI-written chat explanations, edit `.env` and set either `GEMINI_API_KEY` or `OPENAI_API_KEY`. Do not commit `.env`.

To enable Firebase login in the React development server, create its local environment file:

```powershell
Copy-Item .env.example .\web-tool\frontend\.env.local
```

Then fill in the `VITE_FIREBASE_*` values. Login is optional for local testing while `REQUIRE_AUTH=false`.

## 3. Start the FastAPI backend

Open PowerShell in the repository root:

```powershell
cd .\web-tool\backend
py -3.10 -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Keep this window open. Verify the backend at [http://127.0.0.1:8000/api/health](http://127.0.0.1:8000/api/health).

## 4. Start the React frontend

Open a second PowerShell window:

```powershell
cd $HOME\Downloads\stomaspot\web-tool\frontend
npm ci
npm run dev
```

Open [http://127.0.0.1:5173](http://127.0.0.1:5173).

Use the plus button in the chat bar to select one image, several images, or a folder. The maximum batch size is 30 supported microscopy images. For a single image, use **Edit Detections** to delete an incorrect outline or draw a missing stoma; the displayed count and downloaded count report update with those corrections.

## Counting output

STOMASPOT reports only stomata counts. It does not calculate or present length, width, area, aspect ratio, perimeter, or physical calibration results.

Each YOLO11s segmentation mask represents one detected stoma. The count equals the number of retained masks at the selected confidence and IoU thresholds. The green outlines allow users to inspect what the model counted before using the result. The magnification selector records whether the uploaded image was acquired at `4x`, `5x`, `10x`, `20x`, `40x`, or `100x`; it does not scale or otherwise change the count.

## Model artifacts

Results on the 75 internal-test images. Each confidence threshold was chosen on the validation images only. NMS IoU is 0.70. Precision, recall and F1 use mask matching at IoU 0.50. Count error and bias are stomata per image; positive bias means overcounting.

| Directory | Confidence | Precision | Recall | F1 | Count MAE | Count bias | Application role |
|---|---:|---:|---:|---:|---:|---:|---|
| `models/yolov8n_stomata_seed0` | 0.45 | 0.935 | 0.973 | 0.954 | 3.35 | +2.47 | Comparison |
| `models/yolov8s_stomata_seed0` | 0.45 | 0.938 | 0.964 | 0.951 | 3.13 | +1.72 | Comparison |
| `models/yolo11n_stomata_seed0` | 0.45 | 0.927 | 0.965 | 0.946 | 4.09 | +2.47 | Comparison |
| `models/yolo11s_stomata_seed0` | 0.40 | 0.916 | 0.980 | 0.947 | 4.53 | +4.24 | Deployed default |

The deployed YOLO11s model has the highest recall here. It also has the largest count error and overcounting bias.

These results come from one training seed and an image-level split. Independence between plants, leaves or slides is not verified, and external validation is pending. Details are in [`evaluation/`](evaluation/).

To run the backend with another compatible weight, set an absolute path in `.env`:

```dotenv
STOMASPOT_MODEL_PATH=C:\path\to\stomaspot\models\yolo11s_stomata_seed0\weights\best.pt
```

## Optional Docker run

Docker packages the React build, FastAPI server, and default YOLO11s weight into one image:

```powershell
docker build -t stomaspot .
docker run --rm -p 7860:7860 --env-file .env stomaspot
```

Open [http://127.0.0.1:7860](http://127.0.0.1:7860).

## Vercel frontend with Hugging Face inference

The React interface can be deployed independently to Vercel while FastAPI and YOLO11s continue running on Hugging Face. Configure the Vercel project with `web-tool/frontend` as its root directory and set these environment variables for Production:

```dotenv
VITE_API_BASE_URL=https://guruchandarkr-stomata-analyzer.hf.space
VITE_FIREBASE_API_KEY=your_firebase_web_api_key
VITE_FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your_project_id
VITE_FIREBASE_STORAGE_BUCKET=your_storage_bucket
VITE_FIREBASE_MESSAGING_SENDER_ID=your_sender_id
VITE_FIREBASE_APP_ID=your_web_app_id
```

Add the production Vercel domain to both the FastAPI `CORS_ORIGINS` setting and Firebase Authentication's authorized domains. Browser uploads must go directly to Hugging Face rather than through a Vercel Function so that microscopy images are not restricted by Vercel's function payload limit.

## Generated files

Runtime uploads, annotations, count reports, and batch archives are written under `web-tool/backend/outputs`. This directory is excluded from Git. Generated artifacts expire according to the cleanup settings in `.env`.

## Common Windows problems

**PowerShell blocks virtual-environment activation**

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

**Model weight was not downloaded**

```powershell
git lfs install
git lfs pull
```

**Port 8000 or 5173 is already in use**

Close the older backend/frontend process, or start the service on another free port. If the backend port changes, update the frontend development proxy in `web-tool/frontend/vite.config.js`.

**AI explanation is unavailable**

Inference does not depend on an AI key. Check the annotated image, count report, and deterministic summary; then verify the selected API key separately if AI-written explanations are required.
