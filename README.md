# FrostGuard AI 🧊
### Cold Chain Command Center — Real-Time Healthcare Logistics Intelligence

> A fleet monitoring system for cold-chain medical cargo, built for Gujarat's pharmaceutical and blood-bank logistics corridors. The fleet and its telemetry are simulated; see the data note below.

[![Live Demo](https://img.shields.io/badge/Live_Demo-FrostGuard_AI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://frostgaurd-ai-final-repo-team-red-dragon.onrender.com)

---

## Tech Stack

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.67-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Optional-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Optional-000000?style=for-the-badge&logo=flask&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.8-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-3.1-150458?style=for-the-badge&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-2.5-013243?style=for-the-badge&logo=numpy&logoColor=white)
![Supabase](https://img.shields.io/badge/Supabase-Optional-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google_Gemini-Optional-4285F4?style=for-the-badge&logo=google&logoColor=white)
![PyDeck](https://img.shields.io/badge/PyDeck-Maps-FF6B35?style=for-the-badge&logo=mapbox&logoColor=white)

---

## Team

![Sharang](https://img.shields.io/badge/Sharang-Product_Owner-6C3483?style=for-the-badge&logo=producthunt&logoColor=white)
![Alan](https://img.shields.io/badge/Alan-Business_SPOC-1A5276?style=for-the-badge&logo=handshake&logoColor=white)
![Sujal](https://img.shields.io/badge/Sujal-Tech_Lead-E74C3C?style=for-the-badge&logo=lightning&logoColor=white)
![Ritik](https://img.shields.io/badge/Ritik-Developer-2ECC71?style=for-the-badge&logo=github&logoColor=white)
![Rohit](https://img.shields.io/badge/Rohit-Developer-2ECC71?style=for-the-badge&logo=github&logoColor=white)
![Danish](https://img.shields.io/badge/Danish-QA-F39C12?style=for-the-badge&logo=checkmarx&logoColor=white)
![Dheeraj](https://img.shields.io/badge/Dheeraj-Intern-95A5A6?style=for-the-badge&logo=graduationcap&logoColor=white)

---

## The Problem

India's cold chain for healthcare — vaccines, insulin, blood bags, organ transport — is critically under-monitored. A single temperature breach can destroy an entire shipment worth lakhs of rupees and, more importantly, put patient lives at risk. Existing solutions offer basic GPS tracking but no predictive intelligence.

**FrostGuard AI solves this.**

---

## What It Does

FrostGuard AI is a live Streamlit dashboard that monitors a fleet of 13 medical cargo trucks. It doesn't just show you what's happening — it forecasts what's *about to* happen and recommends the nearest safe cold storage before a breach occurs.

| Capability | How |
|---|---|
| Live fleet monitoring | 13 simulated trucks on real OSRM road routes, refreshed every 3–6 s by Streamlit fragments |
| Breach prediction | HistGradientBoosting forecaster predicts the temperature change out to a 30 s horizon |
| Anomaly detection | Isolation Forest flags irregular thermal behavior |
| Smart rerouting | KNN (scikit-learn `NearestNeighbors`) picks the nearest of 16 cold-storage nodes when a truck is at risk |
| Voice alerts | Browser Web Speech API, fires once per breach episode |
| Failure injection | **Inject Failure** button simulates a compressor fault so you can watch the pipeline react |

> **Data note:** the fleet is simulated and the models are trained on a synthetic thermal simulator (`frost_ml.simulate_trace`). They have not been validated on real sensor data.

---

## Demo

### Run with Docker (recommended)

You need [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows / macOS) or Docker Engine (Linux), and it must be **running**.

```bash
git clone https://github.com/sujalmakwana200/Frostgaurd-AI-Final-Repo-Team-Red-Dragon.git
cd Frostgaurd-AI-Final-Repo-Team-Red-Dragon

# 1. Build the image (a few minutes the first time; cached afterwards)
docker build -t frostguard-ai .

# 2. Run the container and publish port 8501
docker run --rm --name frostguard -p 8501:8501 -e PORT=8501 frostguard-ai
```

Open **http://localhost:8501**. Press `Ctrl+C` to stop (`--rm` removes the container for you).

Check that it is healthy from a second terminal:

```bash
curl http://localhost:8501/_stcore/health        # prints: ok
# Windows PowerShell: use curl.exe (plain "curl" is an alias for Invoke-WebRequest)
curl.exe http://localhost:8501/_stcore/health
```

To run it in the background instead:

```bash
docker run -d --name frostguard -p 8501:8501 -e PORT=8501 frostguard-ai
docker logs -f frostguard              # follow the logs
docker stop frostguard && docker rm frostguard
```

> **Why `-e PORT=8501`?** The container starts Streamlit on whatever `$PORT` is set to (Render sets it automatically) and falls back to **10000** when it is not set. The flag makes the app listen on the port you publish with `-p`. Without it, use `-p 8501:10000` instead.

<details>
<summary><b>Troubleshooting Docker</b></summary>

| Symptom | Cause and fix |
|---|---|
| `Cannot connect to the Docker daemon` / `docker: command not found` | Docker is not running or not installed. Start Docker Desktop and wait until it says it is running. |
| The page does not load but the container is up | `PORT` was not set. Re-run with `-e PORT=8501`, or publish `-p 8501:10000`. |
| `port is already allocated` | Something else uses 8501. Change the left number: `-p 8502:8501`, then open `http://localhost:8502`. |
| `exec ./start.sh: no such file or directory` or `required file not found` (Windows) | `start.sh` was checked out with Windows (CRLF) line endings, which Linux cannot run. The repo's `.gitattributes` prevents this on a fresh clone. On an existing clone, `git pull` first, then restore the file with the commands below and rebuild. |
| The first page load takes around 10 s on a small CPU | Normal. The models and map are built once after the server starts; later loads are fast. |
| `docker build` cannot download packages | A network or proxy problem while running `pip install`. Retry; the dependency versions are pinned, so the result is the same each time. |

Fix for an existing Windows clone (after `git pull`), then run `docker build` again:

```powershell
Remove-Item start.sh
git checkout -- start.sh
```

</details>

### Run locally with Python

```bash
git clone https://github.com/sujalmakwana200/Frostgaurd-AI-Final-Repo-Team-Red-Dragon.git
cd Frostgaurd-AI-Final-Repo-Team-Red-Dragon
python -m venv .venv
.venv\Scripts\activate            # Windows      (macOS / Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run main_dashboard.py
```

Open `http://localhost:8501`. Use Python 3.12, the version CI and the Docker image use. The dashboard is self-contained: it loads the pre-trained model (`frostguard_ml.joblib`) and runs inference in-process, so nothing else has to be started. When run locally it also starts the optional `api.py` in the background on `127.0.0.1:5000`; set `FROSTGUARD_START_API=0` to skip that.

**Demo flow:**
1. Use the truck selector to browse all 13 active trucks
2. Scroll below the map to view live fleet detail cards
3. Hit **Inject Failure** on any truck to simulate a breach event
4. Watch the KNN reroute kick in and the voice alert fire
5. Check the Event Log panel for a timestamped breach history

When no live telemetry source is connected the dashboard says **Demo mode** and shows the simulated fleet.

---

## System Architecture

```
docker run … / streamlit run main_dashboard.py      (one Streamlit process)
        │
        ├── get_ml_engine()   loads frostguard_ml.joblib  (no training at boot)
        ├── get_knn_router()  fits NearestNeighbors on the 16 cold-storage nodes
        ├── routes_cache.json precomputed OSRM road geometries (no network at boot)
        ├── demo_fleet()      simulates 13 trucks each refresh
        │        └── FrostGuardML.analyze() → risk, forecast, anomaly, breach probability
        ├── start_api_service()  starts api.py on 127.0.0.1:5000 (local runs only)
        └── Streamlit fragments render: map · metrics · alerts · fleet cards · event log
```

The map draws simplified copies of the road routes (about 5 m tolerance for the active route, about 55 m for the faint background routes). The simulation still uses the full-resolution routes. This keeps each map refresh at roughly 0.3 MB instead of about 3.5 MB.

### Optional standalone services (not required by the dashboard)

`api.py` (FastAPI) is a REST backend for telemetry ingestion. The dashboard merges live data over its simulation when it finds the API running.

| Service | Run with | Notes |
|---|---|---|
| `api.py` | started by the dashboard locally, or `uvicorn api:app --host 127.0.0.1 --port 5000` | Routes: `GET /health`, `/latest`, `/fleet` (open) and `POST /telemetry`, `/command`, `/reset` (need the `X-FrostGuard-Key` header). Writes are refused with **503** if `FROSTGUARD_API_KEY` is not set and **401** if the key is wrong. Fleet state is kept in memory, so run a single instance. Its reroute logic is a placeholder, not the trained KNN. |
| `trip_replay.py` | `python trip_replay.py` | Replays a bag from `data/healthcare_iot_target_dataset.csv` (not committed) to `:5000/telemetry`, sending `FROSTGUARD_API_KEY` from the environment. |

The API is not started on Render or Streamlit Cloud: it listens on `127.0.0.1` only, so nothing outside the container could reach it. Set `FROSTGUARD_START_API=1` to force it.

---

## ML Pipeline

The ML engine (`frost_ml.py`) runs two models in tandem, each on its own feature set:

- **Forecaster features (12):** `temperature`, `temp_delta`, `temp_delta_2`, `temp_delta_3`, `temp_delta_6`, `temp_rolling_mean_6`, `temp_rolling_std_6`, `temp_range_6`, `door_open`, `ambient_temp_c`, `headroom_c`, `minutes_above_safe`
- **Detector features (8):** `temperature`, `temp_delta`, `temp_delta_2`, `temp_delta_3`, `temp_rolling_std_6`, `temp_range_6`, `door_open`, `ambient_temp_c`

### Models

**1. Isolation Forest — Anomaly Detector**
- Detects abnormal thermal patterns (e.g. sudden spike, sensor drift, door left open)
- Trained on 48,000 rows from the built-in thermal simulator (200 traces × 300 steps, with injected faults)
- Outputs: `anomaly: bool`, `anomaly_score: 0–100`

**2. HistGradientBoostingRegressor — Temperature Forecaster**
- Direct multi-horizon forecasting: separate models predict the temperature *change* at 20%, 50% and 100% of the 30 s window, then interpolate (avoids compounding error)
- Targets are `truth[t+h] − measured[t]`, so the model can't score well by just echoing the current reading
- Outputs: `predicted_temp_30s`, `forecast_series`, `time_to_critical_sec`

**3. KNN — Facility Router (in `main_dashboard.py`)**
- `NearestNeighbors` over the lat/lon of the 16 cold-storage nodes, queried with the truck's GPS position
- `knn_adapter.py`, `train_knn.py` and `frostguard_knn.joblib` hold a separate `KNeighborsClassifier` breach-risk experiment (15-feature telemetry vector). The running dashboard and API do not load it.
- 16 storage nodes across Gujarat, Mumbai, Nashik, Indore, Jaipur, Delhi, Vellore, Bangalore, Chennai

**Composite breach probability** fuses forecast headroom + anomaly score into a single 0–100 risk index per truck.

### Model Performance
Metrics are computed on held-out simulated traces (split by trace, 11,600 validation rows, 30 s horizon) and compared against a "nothing changes" persistence baseline. They are printed at training time and stored in the model artifact.

| Metric | Value |
|---|---|
| Forecast MAE | 0.32 °C (persistence baseline: 0.45 °C) |
| Forecast RMSE | 0.51 °C |
| Skill vs persistence | +0.29 overall, +0.26 on fault windows |
| R² of the predicted temperature | 0.84 |

These numbers show how well the models learned the simulator. They are not a measure of accuracy on real trucks.

---

## Fleet Coverage

**Regional — Gujarat Corridor**
```
Vadodara  →  Ahmedabad · Anand · Sanand · Gandhinagar
Nadiad    →  Gandhinagar · Ahmedabad
Anand     →  Ahmedabad · Gandhinagar
```

**Long-Haul — National**
```
Mumbai    →  Delhi · Jaipur
Chennai   →  Bangalore
Ahmedabad →  Chennai
```

---

## Cold Storage Network

16 mapped facilities including:
- GAIMFP PPC Cold Store, Vadodara
- Sanand Pharma Cold Chain
- Kheda Vaccine Vault
- Ahmedabad MedCold Depot
- Gujarat Cold Storage Association, Gandhinagar
- Hubs in Mumbai, Nashik, Indore, Jaipur, Delhi, Vellore, Bangalore, Chennai

---

## Project Structure

```
Frostgaurd-AI-Final-Repo-Team-Red-Dragon/
├── main_dashboard.py          # Streamlit entry point — run this
├── frost_ml.py                # Core ML engine (simulator, training, inference)
├── config.py                  # Thresholds, COLD_STORAGES (single source of truth), paths
├── frostguard_ml.joblib       # Pre-trained forecaster + detector (loaded at boot)
├── routes_cache.json          # Precomputed OSRM road routes
├── frostguard_knn.joblib      # Pre-trained KNN breach-risk classifier (experiment, not loaded by the app)
├── knn_adapter.py             # KNN adapter + synthetic training data
├── train_model.py             # Retrain frostguard_ml.joblib
├── train_knn.py               # Retrain frostguard_knn.joblib
├── precompute_routes.py       # Regenerate routes_cache.json (needs internet)
├── api.py / security.py       # Optional REST backend for telemetry + API-key check
├── trip_replay.py             # Replay dataset telemetry to the backend
├── tests/                     # test_api.py (API) and test_safety.py (models, dashboard boot, budgets)
├── index.html                 # Static landing page for search engines (host separately)
├── Dockerfile                 # python:3.12-slim, starts start.sh
├── start.sh                   # Launches Streamlit on $PORT (default 10000)
├── .dockerignore              # Keeps .git, caches and logs out of the image
├── .gitattributes             # Forces LF line endings for start.sh and the Dockerfile
├── .github/
│   ├── workflows/ci.yml       # CI: lint → tests → Docker build + health check
│   └── dependabot.yml         # Weekly dependency update PRs
├── .devcontainer/             # Dev container config (VS Code / GitHub Codespaces)
├── render.yaml                # Render deployment config
├── ruff.toml                  # Lint rules (syntax errors and undefined names)
├── requirements.txt           # Runtime dependencies, pinned to exact versions
└── requirements-dev.txt       # Adds pytest, httpx, ruff for development and CI
```

Generated at runtime / not committed: `fleet_logs.csv`, `logs/`, and the optional `data/healthcare_iot_target_dataset.csv`.

### Retraining artifacts

```bash
python train_model.py        # rewrites frostguard_ml.joblib
python train_knn.py          # rewrites frostguard_knn.joblib
python precompute_routes.py  # rewrites routes_cache.json (needs internet)
```

`scikit-learn` is pinned (`==1.8.0`) because each artifact records the version it was trained with and is rejected if it doesn't match. A test in CI loads every `.joblib` file, so a mismatch fails the build. If you change the pin, rerun the training scripts and commit the new artifacts.

## Deployment

The `Dockerfile` starts `start.sh`, which binds to `$PORT` (set by Render) and falls back to 10000 when it is unset; pass `-e PORT=8501` when running locally (see **Demo**). `render.yaml` configures the Render service and its `/_stcore/health` health check, and sets `autoDeployTrigger: checksPass` so Render deploys only after CI passes. If the service was created by hand in the Render dashboard instead of from the Blueprint, set **Settings → Build & Deploy → Auto-Deploy → After CI Checks Pass** there.

Streamlit Community Cloud can also run `main_dashboard.py` directly (choose Python 3.12). It redeploys on every push, so it is not gated by CI.

### CI/CD

Every push and pull request to `main` runs GitHub Actions (`.github/workflows/ci.yml`):

1. **Lint:** `ruff` checks for syntax errors and undefined names
2. **Tests:** 26 tests covering the API, model files, dashboard boot, map payload size, and leaked secrets
3. **Docker:** builds the image, loads the models inside it, and waits for the container's health check
4. **CI passed:** one summary check to require in the `main` branch protection rule

Dependabot opens weekly pull requests for dependency updates, and CI runs on each one before it can merge.

---

## Limitations & Future Improvements

While FrostGuard AI demonstrates a robust cold-chain monitoring system, there are areas for further enhancement:

**Current Limitations:**
- Relies on simulated telemetry instead of real IoT hardware integration
- Network latency and packet loss handling can be improved for rural deployments
- ML models are trained on a synthetic thermal simulator, not real sensor data, and need real-world validation
- Static cold storage nodes — dynamic availability is not yet considered
- The optional API keeps fleet state in memory, so it cannot be scaled beyond one instance without a shared store

**Future Improvements:**
- Integration with real IoT sensors for live deployment
- Advanced deep learning models for improved prediction accuracy
- Dynamic cold storage discovery based on real-time availability
- Mobile app for drivers with real-time alerts and instructions
- Offline-first capabilities for low-connectivity regions
- Split the dashboard, telemetry API, ML scoring and routing into separate containers

---

## Environment Variables

All optional. The app runs fully offline without any of these.

| Variable | Purpose |
|---|---|
| `PORT` | Port Streamlit listens on in the container. Render sets it; the default is 10000. |
| `FROSTGUARD_START_API` | `1` forces the dashboard to start `api.py`, `0` skips it. Default: on for local runs, off on Render and Streamlit Cloud. |
| `FROSTGUARD_API_KEY` | Key the API requires in the `X-FrostGuard-Key` header for `POST` routes. If unset, writes are refused. |
| `ALLOWED_ORIGINS` | Comma-separated CORS origins for the API. Default: `http://localhost:8501` and `http://127.0.0.1:8501`. |
| `DATASET_PATH` | Override path to the healthcare IoT CSV |
| `RENDER` | Set by Render itself; makes the dashboard skip starting the API |

---

## Verification

```bash
pip install -r requirements-dev.txt

ruff check .          # syntax errors and undefined names
pytest -q             # 26 tests: API, models, dashboard boot, map payload, secrets

# Compile check — all modules
python -m py_compile main_dashboard.py api.py frost_ml.py knn_adapter.py config.py security.py trip_replay.py train_model.py train_knn.py precompute_routes.py
```

With the container running (see **Demo**), `curl http://localhost:8501/_stcore/health` should print `ok`.

---

*FrostGuard AI · IIIT Vadodara · 2026*  
*Designed for cold-chain intelligence across India's healthcare logistics network.*
