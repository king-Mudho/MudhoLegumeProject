# Legume Doctor: audit, fixes and path to revenue

*Audit date: 16 Dec 2026. Covers `Backend/`, `bean-plant-diseases/`, `Train/` and the repository itself.*

## 1. Summary

The product idea is useful and the stack (Django + Ionic/Capacitor + Keras) is a sound base.
The original code had problems that ruled out charging for it:

1. **The model was fed the wrong input.** It was trained on pixels scaled to 0–1, but the API sent
   raw 0–255 values. On the official test set this cut accuracy from 80.5% to 69.5%, and only
   **10 of 43 Bean Rust leaves** were detected.
2. **The confidence shown to users was wrong.** The old code showed `softmax(probabilities)[0]`,
   which is the probability of *Angular Leaf Spot* passed through softmax a second time.
   A healthy leaf showed about 21%, and every prediction was internally "100%".
3. **Bean Rust results never had treatment info.** The model's label `"been rust"` never matched
   the database name "Bean Rust". (The other disease was stored as "Angular Leaf *Sport*".)
4. **Security:** the secret key was committed, `DEBUG=True`, any host and any CORS origin were allowed,
   and diagnosis needed no login. The SQLite DB (with password hashes), users' uploaded photos and a
   Windows virtualenv were committed to git.
5. **Claims in the app were not true:** "95% accuracy, 12 disease types, 5k+ farmers, 60% yield
   improvement". Selling with such claims risks consumer-protection trouble.

All of the above is fixed in this change, and covered by tests. Section 3 lists the remaining
issues, some of which **need you to act**.

## 2. Measured model performance

Model `Backend/legumebeans.h5`, official *beans* test split, 128 images:

| | Old serving code | Fixed serving code |
|---|---|---|
| Accuracy | 69.5% | **80.5%** |
| Angular Leaf Spot found | 39 / 43 | 42 / 43 |
| Bean Rust found | **10 / 43** | 27 / 43 |
| Healthy found | 40 / 42 | 34 / 42 |
| Confidence ≥ 0.8 | always "1.0" | 77% of images, **88.9% accurate** |

**Update (retrained, model `effb0-v2`):** an EfficientNetB0 transfer-learning model
(`Train/train_transfer.py`) now serves by default. Same 128 test images, evaluated once:

| | `cnn-v1` (fixed) | `effb0-v2` |
|---|---|---|
| Accuracy | 80.5% | **96.9%** |
| Angular Leaf Spot found | 42 / 43 | 41 / 43 |
| Bean Rust found | 27 / 43 | **41 / 43** |
| Healthy found | 34 / 42 | **42 / 42** |
| Confidence ≥ 0.8 | 77% of images, 88.9% accurate | 95% of images, **98.3% accurate** |

The remaining errors are Angular Leaf Spot vs Bean Rust confusions (2 each way). These test images
come from the same source as the training data, so accuracy on local farm photos still has to be
measured.

## 3. Findings

Severity: 🔴 critical, 🟠 high, 🟡 medium, ⚪ low. ✅ = fixed in this change.

### Backend

| # | Sev | Finding | Status |
|---|---|---|---|
| B1 | 🔴 | Train/serve preprocessing mismatch (no `/255`) | ✅ `management/ml.py` |
| B2 | 🔴 | `predictions.index(1.0)` gives HTTP 500 whenever the output is not exactly 1.0 | ✅ argmax |
| B3 | 🔴 | Hard-coded `SECRET_KEY`, `DEBUG=True`, `ALLOWED_HOSTS=*`, `CORS_ALLOW_ALL_ORIGINS` | ✅ env-driven; prod refuses to start without a key |
| B4 | 🟠 | Diagnosis endpoint public & `csrf_exempt` (no abuse control, no accounting) | ✅ JWT required, per-minute throttle, daily quota |
| B5 | 🟠 | Model reloaded from disk on **every request** (slow, memory spikes) | ✅ loaded once per process |
| B6 | 🟠 | Uploads stored under client-controlled file names, no type/size validation | ✅ random names, Pillow verify, JPEG/PNG/WEBP only, 8 MB cap, decompression-bomb guard |
| B7 | 🟠 | Label to disease lookup by `icontains` never matched Bean Rust | ✅ `Disease.label` + data migration |
| B8 | 🟠 | Wrong confidence value returned | ✅ |
| B9 | 🟡 | SPA catch-all route swallowed unknown `/api/...` URLs (returned HTML 200) | ✅ |
| B10 | 🟡 | Registration: password policy not applied, mismatch check in `create()`, errors not readable | ✅ |
| B11 | 🟡 | No history / audit trail of diagnoses | ✅ `Diagnosis` model, `/api/diagnoses/`, admin |
| B12 | 🟡 | No tests (empty `tests.py`) | ✅ 24 tests |
| B13 | 🟡 | Unpinned requirements, unused `graphene-django`, duplicates | ✅ pinned; Django 5.2 LTS |
| B14 | 🟡 | `print()` debugging, no logging, no health check | ✅ logging, `/api/health/` |
| B15 | ⚪ | Tokens never expire/revoke on logout | ✅ rotation + blacklist, `/api/token/logout/` |
| B16 | 🟡 | Images stored on local disk: does not scale past one server | Open: move to S3-compatible storage (`django-storages`) |
| B17 | 🟡 | No password reset or email verification | Open |
| B18 | ⚪ | No error monitoring | Open: add Sentry (free tier) |

### Mobile / web app

| # | Sev | Finding | Status |
|---|---|---|---|
| F1 | 🔴 | API URL hard-coded to `http://127.0.0.1:8000`, so the Android app could never reach a server | ✅ `VITE_API_BASE_URL` |
| F2 | 🟠 | No route guards: `/home` reachable without login | ✅ |
| F3 | 🟠 | Token never sent with requests; no refresh; access token logged to console | ✅ axios client with refresh |
| F4 | 🟠 | Misleading marketing stats | ✅ replaced with true figures |
| F5 | 🟡 | "Admin Portal" link shown to every user | ✅ staff only |
| F6 | 🟡 | Missing translation keys rendered as raw keys ("welcomeBack") | ✅ English keys added |
| F7 | 🟡 | Signup errors never shown (read `message` that the API didn't send) | ✅ |
| F8 | 🟡 | No handling for healthy / low-confidence results; no disclaimer | ✅ |
| F9 | 🟡 | `npm run build` used `sudo mv` (fails on Windows/CI) | ✅ `build:backend` |
| F10 | 🟠 | Capacitor `appId` is still the template `io.ionic.starter` | **You decide**: pick a permanent ID (e.g. `com.mudhotech.legumedoctor`) **before** the first Play Store upload. It cannot change later. |
| F11 | 🟡 | chiShona/isiNdebele cover only the login screen; most UI text is hard-coded English | Open: needs native speakers |
| F12 | 🟡 | `MainMenuPage` nests a second `BrowserRouter` inside `IonReactRouter` | Open (works; refactor later) |
| F13 | ⚪ | Bootstrap + Ionic both bundled: JS chunk > 500 kB | Open: pick one UI kit, code-split |
| F14 | ⚪ | Android release signing / `versionCode` not set up | Open |

### Training / data

| # | Sev | Finding | Status |
|---|---|---|---|
| T1 | 🟠 | `data.json` is invalid JSON, and its Angular Leaf Spot text describes a **cucumber** bacterium (*P. syringae* pv. *lachrymans*). The bean disease is fungal (*Pseudocercospora/Phaeoisariopsis griseola*). | ✅ knowledge base now seeded from the correct DB content (`management/fixtures/diseases.json`). Delete `data.json`. |
| T2 | 🟡 | `Train/requirements.txt` pointed at a local `.whl` on another machine | ✅ |
| T3 | 🟡 | `streamlit.py` had the same preprocessing bug | ✅ |
| T4 | 🟡 | `comparing models.py` plots made-up numbers (0.85 / 0.82), not measurements | Open: compute from real evaluations |
| T5 | 🟡 | `MobileNetV2.py` scales to [0,1]; MobileNetV2 expects `preprocess_input` ([-1,1]) | Superseded by `train_transfer.py` |
| T6 | ⚪ | Model files duplicated in `Train/` and `Backend/`, all in git | Open: Git LFS or object storage |

### Repository: needs your action

| # | Sev | Finding | What to do |
|---|---|---|---|
| R1 | 🔴 | `db.sqlite3` (user accounts + password hashes), 45 user photos, the old secret key and a virtualenv were committed and pushed to GitHub | Now untracked and git-ignored. **They are still in the git history.** If the repo is or was public: (1) make it private, (2) purge history with `git filter-repo`, (3) ask existing users to change their passwords. The old secret key is no longer used. |
| R2 | 🟠 | No licence file | Add one. For a commercial product, keep the repo private and use "All rights reserved", or choose a licence deliberately. |
| R3 | 🟠 | No privacy policy / terms. The app stores photos and emails. | Required by Google Play and by Zimbabwe's Cyber and Data Protection Act. Add consent at signup. |

## 4. What was added

- **Diagnosis history** per user, private images, deletable by the user (data-protection friendly).
- **Plan enforcement hook:** `DIAGNOSIS_DAILY_QUOTA` (free-tier allowance). `/api/me/` returns usage, so the app can show "18 scans left today".
- **Model versioning:** every diagnosis records `model_version`, so you can compare models on real traffic.
- **Ops:** Dockerfile (multi-stage, non-root, health check), `docker-compose.yml` with Postgres, `.env.example` files, GitHub Actions CI (lint, migrations check, tests, deploy check, web typecheck/test/build).

## 5. Roadmap to revenue

### Phase 0: before charging anyone (2–4 weeks)
1. Do R1–R3 and F10.
2. Deploy with HTTPS (a small VPS or a container host), Postgres, and S3-compatible storage (B16).
3. Add password reset (B17) and Sentry (B18).
4. Have an agronomist review the disease texts. You are giving pesticide advice, so name active
   ingredients approved locally, give doses and safety intervals, and keep the disclaimer.

### Phase 1: better model = the product (4–8 weeks)
- ✅ **Retrained with transfer learning** (EfficientNetB0, augmentation): Bean Rust recall 95% on the test split (`effb0-v2`).
- **Measure on local photos:** build a labelled set of 100+ Zimbabwean field photos per class, reviewed by an agronomist, and report accuracy on it before making public claims.
- **Collect local field photos.** The *beans* dataset is from Uganda. The diagnosis history (with consent) gives you a labelled-data pipeline: add an "Was this right?" button and an agronomist review queue in the admin.
- **On-device model (TFLite)** for offline use in low-connectivity areas. Retrain with `--no-antialias` to get a TFLite export of the new model. This is also a strong premium feature.
- Add more crops and diseases under the "legume" brand (cowpea, groundnut, soybean). Each new class adds value.

### Phase 2: monetise
| Channel | Offer | Notes |
|---|---|---|
| **Farmers (freemium)** | Free: N scans/day. Premium (monthly): unlimited, history export, offline model, local-language voice advice | Mobile-money checkout (e.g. a Paynow / EcoCash integration). The quota hook already exists. |
| **Agro-dealers & seed/input companies (B2B)** | Branded recommendations, "buy treatment near you" listings | Pay per lead/listing. Keep advice neutral and disclose sponsorship. |
| **NGOs, extension services, government (B2G)** | Dashboard: disease reports by district and time, outbreak alerts | Needs opt-in location on diagnoses + aggregation. Usually the highest-value contracts. |
| **Cooperatives / out-grower schemes** | Multi-user org accounts, field-officer app, reports | Seat-based pricing. Needs an `Organization` model. |
| **API** | Diagnosis API for other agri apps | Per-call pricing. Add API keys and metering on top of the throttles. |

### Phase 3: scale
Usage analytics, A/B tests on the paywall, WhatsApp/USSD channels for feature phones, and
model-performance monitoring per `model_version`.

## 6. How to verify this work

```bash
cd Backend && pip install -r requirements-dev.txt && pytest          # 24 tests
cd bean-plant-diseases && npm ci && npm run typecheck && npm run test.unit
docker compose up --build                                              # full stack on :8000
```
