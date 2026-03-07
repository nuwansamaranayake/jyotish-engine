# Jyotish Engine

**Open Source Vedic Astrology Calculation Engine**

A comprehensive, free, and accurate Vedic astrology calculation API and web interface powered by Swiss Ephemeris. Computes everything from natal charts to complex divisional charts, multiple dasha systems, and advanced techniques from Classical Vedic, KP (Krishnamurti Paddhati), Jaimini, and Nadi traditions.

**Live Demo:** [astroguru.cc](https://astroguru.cc)
**API Docs:** [astroguru.cc/docs](https://astroguru.cc/docs)

---

## Features

### Chart Calculations
- **Natal Chart (D1)** - Rasi chart with all 9 planets + ascendant
- **Divisional Charts (D2-D60)** - Hora, Drekkana, Navamsha, Dashamsha, Dwadasamsha, Shodasamsha, Vimshamsha, Chaturvimshamsha, Nakshatramsha, Trishamsa, Shashtiamsha, and more
- **Ashtakavarga** - Sarva and Bhinna Ashtakavarga grids
- **Shadbala** - Six-fold planetary strength analysis
- **Yoga Detection** - Raja Yogas, Dhana Yogas, and other classical combinations

### Dasha Systems
- **Vimshottari Dasha** - Maha, Antar, Pratyantar periods with dates
- **Yogini Dasha** - 8-planet system with sub-periods
- **Chara Dasha** (Jaimini) - Sign-based dasha system
- **Kaal Chakra Dasha** - Nakshatra-based timing system

### Advanced Systems
- **KP (Krishnamurti Paddhati)** - Sublord theory, cuspal sublords, significators
- **Jaimini Astrology** - Chara Karakas, Arudha Padas, Karakamsha
- **Nadi Astrology** - Nadi analysis and significations
- **Nandi Nadi** - Traditional Nandi Nadi rules
- **Varshaphal** - Annual chart / Tajaka / Solar Return

### Other
- **Transits** - Current planetary transits relative to natal chart
- **Panchanga** - Tithi, Nakshatra, Yoga, Karana, Vara, sunrise/sunset, Rahu Kaal
- **Time Transformer** - IANA timezone handling with DST, historical offsets, and coordinate-based cross-validation

### Technical
- **Swiss Ephemeris** foundation - high-precision planetary calculations
- **Lahiri Ayanamsa** (default, configurable)
- **Whole Sign houses** + **KP Placidus cusps** computed simultaneously
- **Stateless API** - no database required. Input in, JSON out.
- **Single comprehensive endpoint** - one call returns everything

---

## Quick Start

### Docker (Recommended)

```bash
git clone https://github.com/nuwansamaranayake/jyotish-engine.git
cd jyotish-engine
docker-compose up
```

- **API:** http://localhost:8000/docs
- **Web UI:** http://localhost:5173

### Local Development

**Backend:**
```bash
cd backend
pip install -r requirements.txt
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

---

## API Usage

### Generate a Complete Chart

```bash
curl -X POST http://localhost:8000/api/v1/comprehensive/generate \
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

This single endpoint returns the full chart with all divisional charts, all dasha systems, yogas, shadbala, ashtakavarga, KP data, Jaimini data, Nadi analysis, and more. Response is typically 50-200KB of JSON.

### Daily Panchanga

```bash
curl "http://localhost:8000/api/v1/panchanga/today?lat=6.9271&lon=79.8612&tz=Asia/Colombo"
```

### Current Transits

```bash
curl -X POST http://localhost:8000/api/v1/transits/current \
  -H "Content-Type: application/json" \
  -d '{
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata",
    "transit_date": "2026-03-07"
  }'
```

### Full API Documentation

Start the server and visit http://localhost:8000/docs for the interactive Swagger UI, or http://localhost:8000/redoc for ReDoc.

---

## Architecture

```
jyotish-engine/
├── backend/                    # FastAPI calculation service
│   ├── src/
│   │   ├── api/v1/            # REST endpoints
│   │   ├── core/              # Ephemeris, time handling
│   │   ├── calculation/       # All computation modules
│   │   └── models/            # Pydantic schemas
│   ├── data/ephemeris/        # Swiss Ephemeris data files
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                   # React + TypeScript web UI
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── docker/                     # Production configs
│   └── nginx.conf
├── docker-compose.yml
├── LICENSE
└── README.md
```

---

## Contributing

We welcome contributions! Areas where help is especially appreciated:

- **More divisional charts** - complete the full D1-D60 set
- **Additional dasha systems** - Narayana Dasha, Kalachakra Dasha
- **Chart visualization** - improve the chart wheel rendering
- **Testing** - golden test vectors against known-good sources
- **Documentation** - API usage examples, astrological explanations
- **Localization** - translations of the web interface

### Development Setup

1. Fork and clone the repo
2. `docker-compose up` to start both services
3. Backend hot-reload: edit files in `backend/src/`
4. Frontend hot-reload: edit files in `frontend/src/`
5. Run tests: `cd backend && pytest tests/ -v`

---

## License

MIT License - see [LICENSE](LICENSE) for details.

Free to use for personal, commercial, educational, and research purposes.

---

## Acknowledgements

- **Swiss Ephemeris** by Astrodienst - the gold standard for astronomical calculations
- **AstroDB** (astro.com) - for maintaining the world's largest birth data collection
- **Cosmic Nexus** - this engine was extracted from the [Cosmic Nexus](https://cosmicnexus.ai) Vedic astrology platform

---

## Contact

- **GitHub Issues:** [Report bugs or request features](https://github.com/nuwansamaranayake/jyotish-engine/issues)
- **Author:** Nuwan Samaranayake
