[JYOTISH_ENGINE_README.md](https://github.com/user-attachments/files/26547599/JYOTISH_ENGINE_README.md)
<p align="center">
  <img src="frontend/public/assets/images/jyotish-engine-logo.png" alt="Jyotish Engine" width="180" />
</p>

<h1 align="center">Jyotish Engine</h1>

<p align="center">
  <strong>The Most Comprehensive Open-Source Vedic Astrology Calculation Engine</strong><br/>
  <em>97,000+ lines of code · 7 astrological systems · 36+ API endpoints · 224 Python modules</em>
</p>

<p align="center">
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License" /></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/Python-3.10%2B-blue.svg" alt="Python 3.10+" /></a>
  <a href="https://fastapi.tiangolo.com"><img src="https://img.shields.io/badge/FastAPI-0.100%2B-009688.svg" alt="FastAPI" /></a>
  <a href="https://www.astro.com/swisseph/"><img src="https://img.shields.io/badge/Swiss_Ephemeris-Powered-orange.svg" alt="Swiss Ephemeris" /></a>
  <a href="https://astroguru.cc"><img src="https://img.shields.io/badge/Live_Demo-astroguru.cc-brightgreen.svg" alt="Live Demo" /></a>
</p>

<p align="center">
  <a href="#-quick-start">Quick Start</a> · 
  <a href="#-api-usage">API Usage</a> · 
  <a href="#-features-at-a-glance">Features</a> · 
  <a href="#-live-demo">Live Demo</a> · 
  <a href="#-built-entirely-with-claude">Built with Claude</a> · 
  <a href="#-contributing">Contributing</a>
</p>

---

## 🤖 Built Entirely with Claude

<table>
<tr>
<td>
<br/>

> **This entire codebase — 97,000+ lines across 394 files — was architected, implemented, and tested using [Claude Code](https://docs.anthropic.com/en/docs/agents-and-tools/claude-code/overview) and [Claude Opus/Sonnet](https://claude.ai).**

**No human wrote a single line of code by hand.**

The developer ([Nuwan Samaranayake](https://github.com/nuwansamaranayake)) — a software engineer with 30+ years of experience — served as architect, domain expert, and project manager. Claude handled all implementation: the FastAPI backend, the React frontend, the Swiss Ephemeris integrations, the mathematical algorithms for 7 distinct astrological traditions, 62 test files, Docker configurations, and production deployment scripts.

**This project demonstrates what's possible when a domain expert pairs with Claude on complex, specialized software:**

| Metric | Value |
|---|---|
| Total lines of code | **97,021** |
| Total files | **394** |
| Python modules | **224** |
| TypeScript/React components | **142** |
| Test files | **62** |
| API endpoints | **36+** |
| Pydantic models | **18** |
| Astrological systems implemented | **7** |
| Development period | ~4 months of iterative collaboration |
| Lines of code written by hand | **0** |

The complexity here is non-trivial — this is not a CRUD app or a todo list. It involves:

- **Astronomical coordinate mathematics** with arc-second precision via Swiss Ephemeris
- **Historical timezone resolution** spanning 200+ years of calendar changes, DST transitions, and sub-hour offsets
- **Seven competing astrological traditions** (Parashari, KP, Jaimini, Nadi, Nandi Nadi, Tajaka, Bhrigu) — each with distinct mathematical models and conflicting rule systems — unified into a single coherent API
- **Faithful implementation of algorithms** described in Sanskrit texts dating to 200 BCE (*Brihat Parashara Hora Shastra*), requiring deep domain understanding to translate classical instructions into modern computation
- **13 divisional chart mapping schemes**, each with unique mathematical partitioning rules
- **Recursive dasha period calculation** with Nakshatra-based birth balance computation spanning centuries of date arithmetic

All of this was accomplished through structured collaboration between a human domain expert and Claude's coding capabilities.

**Tools used:**
- **Claude Code** — All implementation, testing, debugging, refactoring, deployment
- **Claude Opus & Sonnet** — Architecture planning, specification writing, prompt engineering, code review
- **Claude Projects** — Knowledge management across 100+ specification and prompt documents

<br/>
</td>
</tr>
</table>

---

## 🪐 What is Jyotish Engine?

Jyotish Engine is a **free, open-source REST API and web application** for Vedic (Indian) astrology calculations. It takes birth data as input and returns comprehensive astrological analysis across multiple classical systems — all from a single API call.

**One endpoint. Complete chart. Every system. Sub-second response.**

Most Vedic astrology software is closed-source, desktop-only, Windows-bound, or limited to a single tradition. Jyotish Engine is none of those things:

| Problem | Jyotish Engine |
|---|---|
| Fragmented tools — one for charts, another for dashas, another for KP | **Single API returns everything** in one JSON response (50–200KB) |
| Desktop-only software (JHora, Parashara's Light) | **Cloud-native REST API** — runs anywhere Docker runs |
| Closed-source, no customization | **MIT licensed** — use commercially, fork, modify, embed |
| Limited to one astrological tradition | **7 systems** — Parashari, KP, Jaimini, Nadi, Nandi Nadi, Tajaka, Bhrigu |
| Manual timezone/DST handling (common source of calculation errors) | **Automatic IANA timezone resolution** with 200+ years of historical DST data |
| No API for developers to build on | **36+ REST endpoints** with interactive OpenAPI/Swagger documentation |
| Expensive commercial licenses ($200–500+) | **Free forever.** MIT license. No ads. No tracking. No accounts. |

---

## 🌐 Live Demo

| | |
|---|---|
| **Web Calculator** | **[astroguru.cc](https://astroguru.cc)** — Enter any birth data and explore charts, dashas, KP, Jaimini, and more |
| **Interactive API Docs** | **[astroguru.cc/docs](https://astroguru.cc/docs)** — Try every endpoint directly in your browser |

Free access with rate limits. No account required.

---

## 🚀 Quick Start

### Docker (Recommended — up and running in 60 seconds)

```bash
git clone https://github.com/nuwansamaranayake/jyotish-engine.git
cd jyotish-engine
docker-compose up
```

| Service | URL |
|---|---|
| 🖥️ Web UI | [http://localhost:5173](http://localhost:5173) |
| 📖 API Docs (Swagger) | [http://localhost:8000/docs](http://localhost:8000/docs) |
| 📖 API Docs (ReDoc) | [http://localhost:8000/redoc](http://localhost:8000/redoc) |
| ❤️ Health Check | [http://localhost:8000/api/v1/health](http://localhost:8000/api/v1/health) |

### Local Development

**Backend:**
```bash
cd backend
python -m venv venv && source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

### API Only (No Frontend Needed)

```bash
cd backend
pip install -r requirements.txt
uvicorn src.main:app --host 0.0.0.0 --port 8000
# → http://localhost:8000/docs
```

---

## 📡 API Usage

### One Call — Complete Chart

```bash
curl -X POST http://localhost:8000/api/v1/comprehensive/generate \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Example Person",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "location_name": "New Delhi, India",
    "timezone": "Asia/Kolkata"
  }'
```

**This single call returns a comprehensive JSON response containing:**

```
├── D1 Rasi Chart (planets, houses, signs, nakshatras, dignities)
├── Divisional Charts (D2, D3, D7, D9, D10, D12, D16, D20, D24, D27, D30, D60)
├── Dashas
│   ├── Vimshottari (Maha → Antar → Pratyantar with exact dates)
│   ├── Yogini (8-yogini system with sub-periods)
│   └── Chara / Jaimini (sign-based dasha)
├── Yogas (50+ classical combinations with strength scores)
├── Shadbala (six-fold planetary strength with all sub-components)
├── Ashtakavarga (SAV grid + BAV per planet, transit strength scores)
├── KP Astrology (sublord chain, cuspal sublords, planet significators)
├── Jaimini (Chara Karakas, all 12 Arudha Padas, Karakamsha)
├── Nadi Astrology (150/249 Amsha systems, themes, special flags)
├── Nandi Nadi (traditional rules and significations)
├── Varshaphal / Tajaka (annual chart, Muntha, Sahams, Tajaka yogas)
├── Transits (current planets mapped to natal houses with aspects)
├── Panchanga (tithi, nakshatra, yoga, karana, vara, sunrise/sunset)
├── Aragala (Jaimini interventions on houses)
├── Mrityu Bhaga (critical degrees for each planet)
└── Bhrigu (planet chains, Bhrigu Bindu)
```

### Python

```python
import httpx

chart = httpx.post("http://localhost:8000/api/v1/comprehensive/generate", json={
    "name": "Example",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata"
}).json()

moon_sign = chart["charts"]["d1_rasi"]["planets"]["Moon"]["sign"]
current_dasha = chart["dasha"]["vimshottari"]["current"]
kp_sublords = chart["kp_astrology"]["cuspal_sublords"]
arudha_lagna = chart["jaimini"]["arudha_padas"]["AL"]
```

### JavaScript / TypeScript

```typescript
const chart = await fetch("http://localhost:8000/api/v1/comprehensive/generate", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    name: "Example",
    birth_datetime: "1990-06-15T14:30:00",
    latitude: 28.6139, longitude: 77.2090,
    timezone: "Asia/Kolkata",
  }),
}).then(r => r.json());
```

### Individual Endpoints

```bash
# Daily Panchanga
curl "http://localhost:8000/api/v1/panchanga/today?lat=6.9271&lon=79.8612&tz=Asia/Colombo"

# Current Transits
curl -X POST http://localhost:8000/api/v1/transits/current \
  -H "Content-Type: application/json" \
  -d '{"birth_datetime":"1990-06-15T14:30:00","latitude":28.6139,"longitude":77.2090,"timezone":"Asia/Kolkata","transit_date":"2026-04-07"}'

# Specific Divisional Charts
curl -X POST http://localhost:8000/api/v2/divisional/calculate \
  -H "Content-Type: application/json" \
  -d '{"birth_data":{"name":"Test","birth_datetime":"1990-06-15T14:30:00","latitude":28.6139,"longitude":77.2090,"timezone":"Asia/Kolkata"},"charts":["D1","D9","D10"]}'
```

---

## ✨ Features at a Glance

### 🪐 Seven Astrological Systems Under One Roof

<table>
<tr>
<td width="50%" valign="top">

**🕉️ Parashari (Classical Vedic)**
- D1 Rasi chart — 9 planets + Rahu/Ketu + Ascendant
- 13 divisional charts (D1–D60) with classical mapping
- Vimshottari Dasha — Maha/Antar/Pratyantar with dates
- Yogini Dasha — 8-yogini system
- 50+ yoga detection with strength classification
- Shadbala — complete 6-fold strength breakdown
- Ashtakavarga — SAV & BAV grids with transit scores
- Mrityu Bhaga — critical degree analysis

</td>
<td width="50%" valign="top">

**🎯 KP (Krishnamurti Paddhati)**
- Placidus house cusps with sub-sub-sub lord chain
- Star Lord → Sub Lord → Sub-Sub Lord for all 249 divisions
- All 12 cuspal sublord significators
- Planet significator tables for prediction
- Ruling planets computation

</td>
</tr>
<tr>
<td valign="top">

**♃ Jaimini**
- 7 Chara Karakas (Atmakaraka through Darakaraka)
- All 12 Arudha Padas (AL, A2–A12, Upapada)
- Karakamsha — Navamsha position of Atmakaraka
- Chara Dasha — sign-based major/sub periods
- Argala — planetary interventions on houses

</td>
<td valign="top">

**🔮 Nadi Astrology**
- 150-Amsha division system
- 249-Amsha division system
- Planet themes and theme categories
- Amsha strength quantification
- Special flags: Pushkara, Raja Yoga, Amrita, Kalpavriksha, Mrityu, Dagdha

</td>
</tr>
<tr>
<td valign="top">

**📜 Nandi Nadi**
- Traditional Nandi Nadi rules engine
- Planet significations per house placement
- Combination-based delineation
- Sign-level karakatvas

</td>
<td valign="top">

**☀️ Varshaphal (Tajaka / Solar Return)**
- Annual chart computation
- Muntha position and lord
- Tajaka Yogas (Ithasala, Easarapha, Nakta, etc.)
- Sahams — 16 sensitive points
- Year lord determination

</td>
</tr>
<tr>
<td colspan="2" valign="top">

**🔄 Bhrigu System** — Planet chains and cycles · Bhrigu Bindu computation · Progression sequences

</td>
</tr>
</table>

### 📊 Divisional Charts

| Chart | Code | What It Reveals |
|---|---|---|
| Rasi (Birth Chart) | D1 | Overall life blueprint |
| Hora | D2 | Wealth and financial resources |
| Drekkana | D3 | Siblings, courage, initiative |
| Saptamsha | D7 | Children and progeny |
| **Navamsha** | **D9** | **Marriage, dharma, soul purpose** |
| **Dashamsha** | **D10** | **Career and profession** |
| Dwadasamsha | D12 | Parents and ancestry |
| Shodasamsha | D16 | Vehicles and material comforts |
| Vimshamsha | D20 | Spiritual progress |
| Chaturvimshamsha | D24 | Education and learning |
| Nakshatramsha | D27 | Strengths and weaknesses |
| Trishamsa | D30 | Suffering and challenges |
| **Shashtiamsha** | **D60** | **Past life karma** |

### ⏱️ Timing Systems

| System | Depth | Tradition | Use Case |
|---|---|---|---|
| Vimshottari Dasha | Maha → Antar → Pratyantar | Parashari | Most widely used timing system worldwide |
| Yogini Dasha | Maha → Antar | Classical | Alternative timing, especially for health |
| Chara Dasha | Sign → Sub-sign | Jaimini | Sign-based periods |
| Transits | Real-time positions | Universal | Current planetary influences |
| Varshaphal | Annual chart | Tajaka | Year-by-year analysis |

### 🕉️ Panchanga (Vedic Calendar)

Complete daily panchanga computation for any location on Earth:

- **Tithi** — Lunar day (Shukla/Krishna Paksha) with percentage
- **Nakshatra** — Lunar mansion with pada
- **Yoga** — Sun-Moon angular combination (27 yogas)
- **Karana** — Half-tithi (11 types)
- **Vara** — Weekday with ruling planet
- **Sunrise / Sunset** — Swiss Ephemeris precision
- **Rahu Kaal, Gulika Kaal, Yamaghanda** — Inauspicious time windows
- **Choghadiya** — 8-fold day/night division
- **Abhijit Muhurtha** — Most auspicious daily window

---

## 🔧 Technical Depth

### Computational Complexity

| Component | What It Involves |
|---|---|
| **Swiss Ephemeris Integration** | Julian Day conversion, planetary longitude/latitude/speed, house cusps (Whole Sign + Placidus), Lahiri ayanamsa, nutation, precession |
| **Divisional Chart Mapping** | 13 distinct mathematical partitioning schemes for dividing the zodiac into 2, 3, 7, 9, 10, 12, 16, 20, 24, 27, 30, and 60 parts — each with unique classical rules |
| **Dasha Calculations** | Nakshatra-based period allocation with birth balance computation, recursive sub-period generation to 3 levels, date arithmetic spanning centuries |
| **KP Sublord System** | 249-part zodiac subdivision using unequal Vimshottari proportions, recursive star→sub→sub-sub chain resolution for all cusps and planets |
| **Ashtakavarga** | Binary contribution matrices (8 factors × 12 signs × 7 planets), Sarva/Bhinna aggregation, Trikona and Ekadhipatya reductions |
| **Shadbala** | 6 independent strength calculations (Sthana, Dig, Kala, Cheshta, Naisargika, Drik) each with multiple sub-components |
| **Timezone Engine** | IANA database lookups, historical offset resolution (pre-1970), DST transitions, coordinate→timezone cross-validation, sub-minute offsets |
| **Yoga Detection** | Pattern matching across 50+ combinations involving positions, lordships, conjunctions, aspects, dignities, and mutual relationships |

### Architecture

```
jyotish-engine/
├── backend/                        # Python FastAPI — stateless computation
│   ├── src/
│   │   ├── main.py                 # Entry point + 36 router registrations
│   │   ├── api/v1/                 # 20 endpoint modules
│   │   ├── api/v2/                 # 16 endpoint modules (self-contained input)
│   │   ├── core/                   # Ephemeris, time transformer, planet calculations
│   │   ├── vedic/                  # System-specific calculators (KP, Jaimini, Nadi...)
│   │   ├── services/               # 14 business logic modules
│   │   ├── models/                 # 18 Pydantic request/response schemas
│   │   └── adapters/               # v1 ↔ v2 format converters
│   ├── tests/                      # 62 test files (unit + integration + validation)
│   ├── data/ephemeris/             # Swiss Ephemeris binary data
│   └── Dockerfile
├── frontend/                       # React 18 + TypeScript + Vite
│   ├── src/
│   │   ├── components/             # 22 visualization components
│   │   ├── modules/                # 16 feature modules
│   │   └── shared/                 # Chart wheel, layout, types
│   └── package.json
├── docker/nginx.conf               # Production reverse proxy + rate limiting
├── docker-compose.yml              # One command deployment
└── LICENSE                         # MIT
```

---

## 📋 Full API Reference

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/comprehensive/generate` | **⭐ Complete chart — all systems in one call** |
| `POST` | `/api/v1/charts/calculate` | D1 natal chart |
| `POST` | `/api/v1/divisional/calculate` | Specific divisional charts |
| `POST` | `/api/v1/dashas/vimshottari` | Vimshottari dasha periods |
| `POST` | `/api/v1/dashas/yogini` | Yogini dasha periods |
| `POST` | `/api/v1/dashas/chara` | Chara (Jaimini) dasha |
| `POST` | `/api/v1/yogas/calculate` | Yoga detection and scoring |
| `POST` | `/api/v1/shadbala/calculate` | Six-fold planetary strength |
| `POST` | `/api/v1/ashtakavarga/calculate` | SAV and BAV grids |
| `POST` | `/api/v1/kp/calculate` | KP sublords and significators |
| `POST` | `/api/v1/jaimini/arudha-padas` | All 12 Arudha Padas |
| `POST` | `/api/v1/jaimini/karakamsha` | Karakamsha analysis |
| `POST` | `/api/v1/nadi/calculate` | Nadi Amsha analysis |
| `POST` | `/api/v1/nandi-nadi/calculate` | Nandi Nadi rules |
| `POST` | `/api/v1/varshaphal/calculate` | Annual chart (Tajaka) |
| `POST` | `/api/v1/transits/current` | Current transits vs natal |
| `POST` | `/api/v1/aragala/calculate` | Jaimini Argala |
| `POST` | `/api/v1/mrityu-bhaga/calculate` | Critical degrees |
| `GET`  | `/api/v1/panchanga/today` | Daily panchanga for any location |
| `POST` | `/api/v1/panchanga/moment` | Panchanga at specific datetime |
| `POST` | `/api/v1/panchanga/compute` | Date range panchanga grid |
| `GET`  | `/api/v1/health` | Service health check |

All v2 endpoints mirror v1 with a simplified self-contained interface — just send `birth_data`, no pre-computation needed.

---

## 🧪 Testing

```bash
cd backend
pytest tests/ -v                   # Full suite (62 files)
pytest tests/unit/ -v              # Isolated function tests
pytest tests/integration/ -v       # Full API tests
pytest tests/validation/ -v        # Golden vectors vs reference software
pytest tests/ --cov=src --cov-report=html  # Coverage report
```

Validation tests use golden vectors checked against [drikpanchang.com](https://www.drikpanchang.com/), [Jagannatha Hora](https://www.vedicastrologer.org/jh/), and [Parashara's Light](https://www.parashara.com/).

---

## 📖 For Astrologers

No programming required:

1. Visit **[astroguru.cc](https://astroguru.cc)**
2. Enter birth details — name, date, time, place
3. Click **Calculate**
4. Explore all tabs — D1 chart, divisional charts, dashas, KP, Jaimini, Nadi, and more
5. Click **Download JSON** to save complete chart data

**No account. No payment. No ads. No tracking. Just accurate calculations.**

---

## 🤝 Contributing

Contributions welcome! High-impact areas:

- **More dasha systems** — Narayana, Kalachakra, Ashtottari
- **Ayanamsa options** — Raman, KP, True Chitrapaksha
- **Chart visualization** — improved South/North Indian chart rendering
- **Localization** — Hindi, Tamil, Telugu, Kannada, Bengali, Sinhala
- **Golden test vectors** — validated data for regression testing
- **Documentation** — API examples, astrological explanations

### How to Contribute

1. Fork → branch → implement → test → PR
2. Run `cd backend && pytest tests/ -v` before submitting

---

## 🗺️ Roadmap

- [ ] Narayana & Kalachakra Dasha systems
- [ ] Multiple ayanamsa support
- [ ] North Indian chart rendering
- [ ] Muhurtha (auspicious timing) module
- [ ] Prashna (horary) support
- [ ] Eclipse & planetary war calculations
- [ ] PDF chart reports
- [ ] Multi-language frontend
- [ ] WebSocket real-time transit updates

---

## 📄 License

**MIT License** — free for personal, commercial, educational, and research use.

---

## 🙏 Acknowledgements

- **[Swiss Ephemeris](https://www.astro.com/swisseph/)** by Astrodienst
- **[AstroDB](https://www.astro.com/astro-databank/)** by Astrodienst
- **[Claude](https://claude.ai)** by Anthropic — the AI that implemented this entire codebase
- The classical texts: *Brihat Parashara Hora Shastra*, *Jataka Parijata*, *Phaladeepika*, *Uttara Kalamrita*
- The Jyotish community — for preserving this ancient science across millennia

---

<p align="center">
  <sub>
    Extracted from <a href="https://cosmicnexus.ai">Cosmic Nexus</a> — AI-Powered Vedic Astrology Intelligence Platform<br/>
    Built with ❤️ and <a href="https://claude.ai">Claude</a>
  </sub>
</p>
