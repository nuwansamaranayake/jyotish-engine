<p align="center">
  <img src="frontend/public/assets/images/jyotish-engine-logo.png" alt="Jyotish Engine" width="180">
</p>

<h1 align="center">Jyotish Engine</h1>

<p align="center">
  <strong>Open Source Vedic Astrology Calculation Engine</strong><br>
  Free, accurate, and comprehensive — powered by Swiss Ephemeris
</p>

<p align="center">
  <a href="#-quick-start-5-minutes">Quick Start</a> •
  <a href="#-what-it-calculates">Features</a> •
  <a href="#-api-guide">API Guide</a> •
  <a href="docs/API-REFERENCE.md">Full API Reference</a> •
  <a href="docs/CALCULATIONS.md">Calculation Guide</a>
</p>

---

## What is Jyotish Engine?

Jyotish Engine is a **free, open source API** that performs Vedic (Indian) astrology calculations. You give it a birth date, time, and place — it returns a complete horoscope with planetary positions, divisional charts, dasha periods, yogas, and much more.

**You do NOT need to be a programmer to use it.** If you can install Docker (we'll show you how), you get a working astrology calculator with a web interface on your own computer.

### Who is this for?

- **Astrologers** who want accurate calculations without expensive software
- **Students** learning Vedic astrology who want to see the math behind charts
- **Developers** building astrology apps who need a reliable calculation backend
- **Researchers** studying Jyotish who need programmatic access to chart data

---

## 🚀 Quick Start (5 Minutes)

### What You Need

1. **Docker Desktop** — free software that runs the engine in a container
2. **Git** — to download the code (or you can download a ZIP file instead)

> **Don't have Docker?** Download it free from [docker.com/get-started](https://www.docker.com/get-started/). Install it, open it, and wait until it says "Docker Desktop is running." That's all you need.

### Step 1: Download the Code

Open a **terminal** (Command Prompt on Windows, Terminal on Mac/Linux) and run:

```bash
git clone https://github.com/nuwansamaranayake/jyotish-engine.git
cd jyotish-engine
```

> **Alternative:** Click the green "Code" button on GitHub → "Download ZIP" → extract it → open a terminal in that folder.

### Step 2: Start the Engine

```bash
docker-compose up
```

The first time you run this, Docker will download and build everything. This takes **3-5 minutes**. You'll see lots of text scrolling by — that's normal.

When you see a line like:
```
jyotish-engine-api  | ============================================
jyotish-engine-api  |   CALCULATION ENGINE STARTING
jyotish-engine-api  | ============================================
```

...the engine is ready!

### Step 3: Open the Web Interface

Open your browser and go to:

- 🌐 **Web Interface:** [http://localhost:4201](http://localhost:4201)
- 📖 **API Documentation:** [http://localhost:4200/docs](http://localhost:4200/docs)

### Step 4: Generate Your First Chart

1. Open [http://localhost:4201](http://localhost:4201)
2. Click **Birth Data** in the navigation
3. Enter a name, date, time, and search for the birth location
4. Click **Calculate Chart**
5. Explore the results — planetary positions, houses, nakshatras, and more!

### Stopping the Engine

Press `Ctrl+C` in the terminal, or run:

```bash
docker-compose down
```

### Starting Again Later

Just run `docker-compose up` again. It starts in seconds after the first build.

---

## 🔮 What It Calculates

| Category | What You Get |
|----------|-------------|
| **Birth Chart (D1)** | All 9 planets + Ascendant with rashi, nakshatra, pada, house, dignity |
| **Divisional Charts** | D1, D2 (Hora), D3 (Drekkana), D7 (Saptamsha), D9 (Navamsha), D10 (Dashamsha), D12 (Dwadasamsha), D16, D20, D24, D27, D60 (Shashtiamsha) |
| **Vimshottari Dasha** | Full 120-year timeline with Mahadasha → Antardasha → Pratyantardasha |
| **Yogini Dasha** | 36-year cycle with 8 Yogini periods and sub-periods |
| **Chara Dasha** | Jaimini sign-based dasha with variable durations |
| **Kaal Chakra Dasha** | Nakshatra-based timing with Deha/Jeeva, Savya/Apsavya, Lion's Leap |
| **Ashtakavarga** | Bhinna (per planet) and Sarvashtakavarga (combined) transit strength grids |
| **Shadbala** | Six-fold planetary strength analysis |
| **Yogas & Doshas** | Raja Yoga, Dhana Yoga, Gajakesari, Manglik Dosha, Kaal Sarp Dosha, and more |
| **KP Astrology** | Placidus cusps, sub-lords, significators, ruling planets |
| **Jaimini** | Chara Karakas, Arudha Padas, Karakamsha |
| **Nadi Astrology** | Nadi significations and karmic analysis |
| **Transits** | Current and future planetary transits relative to natal chart |
| **Panchanga** | Tithi, Nakshatra, Yoga, Karana, Vara, Sunrise/Sunset, Rahu Kaal |
| **Varshaphal** | Annual chart (Solar Return / Tajaka) with Muntha and Varshesh |

> **Learn more:** See [docs/CALCULATIONS.md](docs/CALCULATIONS.md) for detailed explanations of each calculation.

---

## 📡 API Guide

Jyotish Engine is an **API-first** project. The web interface is just a frontend — all calculations are done through HTTP API endpoints that return JSON data.

**No API key is needed.** All endpoints are open.

### The Simplest API Call

Generate a natal chart:

```bash
curl -X POST http://localhost:4200/api/v1/charts/generate \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Example",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "location_name": "New Delhi, India",
    "timezone": "Asia/Kolkata"
  }'
```

> **Windows users:** Use PowerShell or replace `\` with `^` in Command Prompt. Or just use the Swagger UI at [http://localhost:4200/docs](http://localhost:4200/docs) — it lets you try every endpoint from your browser.

### The "Give Me Everything" Call

One endpoint returns the **complete chart** — all divisional charts, all dasha systems, yogas, ashtakavarga, KP, Nadi, everything:

```bash
curl -X POST http://localhost:4200/api/v1/comprehensive/generate \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Example",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "location_name": "New Delhi, India",
    "timezone": "Asia/Kolkata"
  }'
```

This returns a large JSON response (50-200 KB) with everything calculated.

### Common Endpoints at a Glance

| What You Want | Method | Endpoint |
|--------------|--------|----------|
| Natal chart (D1) | POST | `/api/v1/charts/generate` |
| All divisional charts | POST | `/api/v1/divisional/calculate` |
| Vimshottari Dasha | POST | `/api/v1/dashas/vimshottari/calculate` |
| Yogini Dasha | POST | `/api/v1/dashas/yogini/calculate` |
| Chara Dasha | POST | `/api/v1/dashas/chara/calculate` |
| Kaal Chakra Dasha | POST | `/api/v1/dashas/kaal_chakra/calculate` |
| All 4 dashas at once | POST | `/api/v1/dashas/comprehensive` |
| Yogas and Doshas | POST | `/api/v1/yogas/detect-all` |
| Ashtakavarga | POST | `/api/v1/ashtakavarga/calculate` |
| KP Astrology | POST | `/api/v1/kp/calculate` |
| Transits (current) | POST | `/api/v1/transits/current` |
| Panchanga | POST | `/api/v1/panchang/calculate` |
| Varshaphal | POST | `/api/v1/varshaphal/calculate` |
| **Everything** | POST | `/api/v1/comprehensive/generate` |

### Input Format

Every POST endpoint expects a JSON body with birth data:

```json
{
  "name": "Person's Name",
  "birth_datetime": "1990-06-15T14:30:00",
  "latitude": 28.6139,
  "longitude": 77.2090,
  "location_name": "New Delhi, India",
  "timezone": "Asia/Kolkata"
}
```

| Field | Required | Description |
|-------|----------|-------------|
| `name` | Yes | Name of the person |
| `birth_datetime` | Yes | Date and time in `YYYY-MM-DDTHH:MM:SS` format |
| `latitude` | Yes | Birth place latitude (decimal degrees, positive = North) |
| `longitude` | Yes | Birth place longitude (decimal degrees, positive = East) |
| `location_name` | No | Human-readable place name |
| `timezone` | Yes | IANA timezone (e.g., `Asia/Kolkata`, `America/New_York`) |
| `ayanamsa_type` | No | Default: `LAHIRI`. Options: `LAHIRI`, `RAMAN`, `KP` |

> **How do I find the timezone?** Use the timezone utility: `GET /api/v2/utils/timezone?latitude=28.6139&longitude=77.2090`

> **Full API Reference:** See [docs/API-REFERENCE.md](docs/API-REFERENCE.md) for every endpoint, parameter, and response field.

### Interactive API Explorer

The best way to learn the API is the built-in **Swagger UI**:

1. Open [http://localhost:4200/docs](http://localhost:4200/docs)
2. Click any endpoint to expand it
3. Click **"Try it out"**
4. Edit the example JSON
5. Click **"Execute"**
6. See the response instantly

---

## 🏗️ Architecture

```
jyotish-engine/
├── backend/                    # Python FastAPI calculation engine
│   ├── src/
│   │   ├── api/v1/            # REST API endpoints
│   │   ├── api/v2/            # Utility endpoints
│   │   ├── core/              # Ephemeris, chart, dasha calculations
│   │   ├── vedic/             # Vedic astrology modules
│   │   ├── services/          # High-level orchestration
│   │   ├── models/            # Data schemas
│   │   └── auth/              # Auth (disabled — open API)
│   ├── data/ephemeris/        # Swiss Ephemeris data files
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                   # React + TypeScript web interface
│   ├── src/
│   ├── package.json
│   └── Dockerfile
├── docs/                       # Documentation
│   ├── API-REFERENCE.md       # Complete API endpoint reference
│   ├── CALCULATIONS.md        # What each calculation means
│   └── TROUBLESHOOTING.md     # Common issues and solutions
├── docker-compose.yml          # One command to start everything
├── LICENSE                     # MIT License
└── README.md                   # You are here
```

### Technical Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python 3.11, FastAPI, Gunicorn |
| Astronomy | Swiss Ephemeris (high-precision planetary calculations) |
| Frontend | React 19, TypeScript, Material UI, Vite |
| Containers | Docker, Docker Compose |
| Ayanamsa | Lahiri (default), Raman, KP configurable |
| House System | Whole Sign (default) + KP Placidus computed simultaneously |

---

## ⚙️ Configuration

### Changing Ports

Edit `docker-compose.yml` to change the port numbers:

```yaml
services:
  backend:
    ports:
      - "4200:8000"    # Change 4200 to your preferred port
  frontend:
    ports:
      - "4201:5173"    # Change 4201 to your preferred port
    environment:
      VITE_API_URL: http://localhost:4200   # Must match backend port above
```

After changing, restart:

```bash
docker-compose down
docker-compose up --build
```

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `EPHEMERIS_PATH` | `/app/data/ephemeris` | Path to Swiss Ephemeris data files |
| `DEBUG` | `false` | Set `true` for single-worker mode with auto-reload |
| `VITE_API_URL` | `http://localhost:4200` | Backend URL the frontend calls |
| `WORKERS` | auto | Number of backend workers (auto = 2/3 of CPU cores) |

### Changing the Ayanamsa

The default ayanamsa is **Lahiri** (Chitrapaksha). To use a different ayanamsa, include it in your API request:

```json
{
  "name": "Example",
  "birth_datetime": "1990-06-15T14:30:00",
  "latitude": 28.6139,
  "longitude": 77.2090,
  "timezone": "Asia/Kolkata",
  "ayanamsa_type": "KP"
}
```

Supported values: `LAHIRI`, `RAMAN`, `KP`

---

## 🛠️ Development Setup

If you want to modify the code (not just use it):

### Backend (Python)

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux
pip install -r requirements.txt
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend (React)

```bash
cd frontend
npm install
npm run dev
```

### Running Tests

```bash
cd backend
pytest tests/ -v
```

---

## 🤝 Contributing

We welcome contributions! Here are some areas where help is especially appreciated:

- **More divisional charts** — complete the full D1-D60 set
- **Additional dasha systems** — Narayana Dasha, Kalachakra Dasha
- **Chart visualization** — improve the chart wheel rendering
- **Testing** — golden test vectors against known-good sources
- **Documentation** — API usage examples, astrological explanations
- **Localization** — translations of the web interface
- **Bug fixes** — see [Issues](https://github.com/nuwansamaranayake/jyotish-engine/issues)

### How to Contribute

1. Fork the repository
2. Create a branch: `git checkout -b my-feature`
3. Make your changes
4. Run `docker-compose up --build` to test
5. Submit a Pull Request

---

## 📜 License

**MIT License** — free to use for personal, commercial, educational, and research purposes. See [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgements

- **[Swiss Ephemeris](https://www.astro.com/swisseph/)** by Astrodienst — the gold standard for astronomical calculations
- **[AstroDB](https://www.astro.com/)** (astro.com) — for maintaining the world's largest birth data collection

---

## 📞 Support

- **GitHub Issues:** [Report bugs or request features](https://github.com/nuwansamaranayake/jyotish-engine/issues)
- **Author:** Nuwan Samaranayake
