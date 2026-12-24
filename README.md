# White Blood Cell Detection App

[![CI](https://github.com/gervasiusrussell/THESIS_WBC_APP/actions/workflows/ci.yml/badge.svg?branch=devops)](https://github.com/gervasiusrussell/THESIS_WBC_APP/actions/workflows/ci.yml)

A Streamlit app that finds, classifies and counts five types of white blood cell in full blood smear images, using a YOLO11m model trained for our undergraduate thesis at BINUS University. The interface is in Indonesian.

> Research demo only. It is not a medical device and must not be used for diagnosis.

## What it does

1. Upload a blood smear image (JPG or PNG).
2. The model marks each cell and counts neutrophils, lymphocytes, monocytes, eosinophils and basophils.
3. Correct the counts by hand if needed, then save them to the session history.
4. View the charts and download the counts as CSV.

## How it is built and checked

```mermaid
flowchart LR
    A[git push] --> B[GitHub Actions]
    B --> C[Lint and test]
    B --> D[Build Docker image]
    D --> E[Start container]
    E --> F[Health check]
    F --> G[Open page with the real model]
```

Every push runs two jobs in parallel:

- **Lint and test:** `ruff`, unit tests for the counting code, a check that the model knows every cell type the app counts, and tests that click through the page (upload, predict, correct, save, reset).
- **Build and start the container:** builds the image, starts it, waits for the health check, then opens the page with the real model.

| File | Purpose |
|---|---|
| `streamlit_app.py` | The user interface |
| `wbc_counting.py` | Counting logic, separate from the interface so it can be tested |
| `best.pt` | YOLO11m weights (RFS experiment) |
| `Dockerfile` | CPU-only image that runs as a non-root user |
| `constraints.txt` | Exact package versions used by Docker and CI |
| `.github/workflows/ci.yml` | The pipeline above |

## Run it

With Docker:

```bash
docker build -t wbc-app .
docker run --rm -p 8501:8501 wbc-app
```

With Python 3.11:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt -c constraints.txt
streamlit run streamlit_app.py
```

Then open http://localhost:8501. Run the tests with `pytest`.

## Model results

Test set of 662 images from [Raabin-WBC](https://raabindata.com), confidence 0.25:

| Training data | Macro F1 (5 cell types) | Macro mAP@50-95 |
|---|---:|---:|
| Baseline | 0.9023 | 0.9146 |
| ML-RUS undersampling | 0.8805 | 0.9086 |
| **RFS oversampling (used here)** | **0.9161** | **0.9248** |

The difference between RFS and the baseline was not statistically significant. The model has not been tested on images from other microscopes or cameras. Training code, data splits and full results are in [wbc-yolo11-rfs-mlrus](https://github.com/gervasiusrussell/wbc-yolo11-rfs-mlrus).

## Authors

Thesis by Hans Ardianta, Jonathan William Gunawan and Gervasius Russell, supervised by Karli Eka Setiawan, S.Si., M.Kom. Data Science Program, BINUS University, 2026.
