# Legume Doctor

AI-assisted detection of bean leaf diseases (**Angular Leaf Spot**, **Bean Rust**, or **Healthy**)
from a single photo, with treatment and prevention guidance. Available in English, with
chiShona and isiNdebele in progress.

| Part | Folder | Stack |
|---|---|---|
| API + web hosting | `Backend/` | Django 5.2 LTS, DRF, SimpleJWT, TensorFlow |
| Mobile & web app | `bean-plant-diseases/` | Ionic React, Capacitor (Android/iOS), Vite |
| Model training | `Train/` | TensorFlow / Keras, TFDS `beans` dataset |

**Model:** CNN, 500×500 RGB input. On the official *beans* test split (128 images) it gets
**80.5% accuracy**. Results with ≥ 80% confidence (77% of images) are right 88.9% of the time.
Predictions below `ML_CONFIDENCE_THRESHOLD` are shown to users as uncertain.
See [docs/AUDIT_AND_ROADMAP.md](docs/AUDIT_AND_ROADMAP.md).

---

## Quick start (local development)

### 1. API

```bash
cd Backend
python -m venv .venv && .venv/Scripts/activate      # Windows (Linux/macOS: source .venv/bin/activate)
pip install -r requirements.txt                       # needs Python 3.12
cp .env.example .env                                  # DJANGO_DEBUG=1 is fine locally
python manage.py migrate
python manage.py seed_diseases                        # loads the disease knowledge base
python manage.py createsuperuser
python manage.py runserver
```

On a machine without TensorFlow, set `ML_BACKEND=fake` in `.env` to get a fixed placeholder prediction.

### 2. App

```bash
cd bean-plant-diseases
npm ci
cp .env.example .env          # set VITE_API_BASE_URL=http://127.0.0.1:8000 for `npm run dev`
npm run dev                   # http://localhost:5173
npm run build:backend         # builds into Backend/dist so Django serves the app at /
```

Android: set `VITE_API_BASE_URL` to your public HTTPS API, then `npx vite build && npx cap sync android && npx cap open android`.

### 3. Tests

```bash
cd Backend && pip install -r requirements-dev.txt && pytest       # no TensorFlow needed
cd bean-plant-diseases && npm run typecheck && npm run test.unit
```

CI runs both on every push (`.github/workflows/ci.yml`).

---

## Production

```bash
cp Backend/.env.example Backend/.env    # set DJANGO_DEBUG=0, DJANGO_SECRET_KEY, DJANGO_ALLOWED_HOSTS, ...
docker compose up --build -d             # Postgres + API + web app on :8000
docker compose exec api python manage.py createsuperuser
```

Put a TLS-terminating proxy (Caddy, nginx, a cloud load balancer) in front of port 8000.
Liveness/readiness probe: `GET /api/health/`.

## API

All endpoints are under `/api/`. Authenticate with `Authorization: Bearer <access>`.

| Method | Path | Auth | Purpose |
|---|---|---|---|
| POST | `/token/` | – | Log in: `{username, password}` → `{access, refresh}` |
| POST | `/token/refresh/` | – | Rotate tokens |
| POST | `/token/logout/` | – | Revoke a refresh token |
| POST | `/register/` | – | Create an account |
| GET | `/me/` | ✓ | Profile + daily usage/quota |
| POST | `/upload/image/` | ✓ | Diagnose an image (multipart `image`, JPEG/PNG/WEBP ≤ 8 MB) |
| GET | `/diagnoses/` | ✓ | The user's diagnosis history (paginated) |
| GET/DELETE | `/diagnoses/<id>/` | ✓ | One diagnosis |
| GET | `/diagnoses/<id>/image/` | ✓ | The uploaded photo (owner/staff only) |
| GET | `/diseases/`, `/diseases/<label>/` | – | Disease knowledge base |
| GET | `/health/` | – | Health check |

Errors always include a human-readable `message` field.

## Training

See `Train/train.ipynb` (Colab). **Serving must use the same preprocessing as training:**
RGB, resize to 500×500, divide pixels by 255 (`Backend/management/ml.py`).
After retraining, copy the `.h5`/`.keras` file to the server, set `ML_MODEL_PATH`, and
increase `ML_MODEL_VERSION` so each diagnosis records which model produced it.
