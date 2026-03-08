# API Reference

Complete reference for all Jyotish Engine API endpoints.

**Base URL:** `http://localhost:4200`
**Authentication:** None required (open API)
**Content Type:** `application/json` for all POST requests
**Interactive Docs:** [http://localhost:4200/docs](http://localhost:4200/docs) (Swagger UI)

---

## Table of Contents

1. [Common Input Format](#common-input-format)
2. [Health Check](#health-check)
3. [Chart Generation](#chart-generation)
4. [Divisional Charts](#divisional-charts)
5. [Dasha Systems](#dasha-systems)
6. [Comprehensive Chart](#comprehensive-chart)
7. [Yogas and Doshas](#yogas-and-doshas)
8. [Ashtakavarga](#ashtakavarga)
9. [Transits](#transits)
10. [KP Astrology](#kp-astrology)
11. [Jaimini Astrology](#jaimini-astrology)
12. [Nadi Astrology](#nadi-astrology)
13. [Panchanga](#panchanga)
14. [Varshaphal](#varshaphal)
15. [Utilities](#utilities)

---

## Common Input Format

Most endpoints accept birth data in this format:

```json
{
  "name": "Person Name",
  "birth_datetime": "1990-06-15T14:30:00",
  "latitude": 28.6139,
  "longitude": 77.2090,
  "location_name": "New Delhi, India",
  "timezone": "Asia/Kolkata",
  "ayanamsa_type": "LAHIRI",
  "house_system": "W"
}
```

### Field Details

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Name of the person |
| `birth_datetime` | string | Yes | ISO 8601 format: `YYYY-MM-DDTHH:MM:SS` (local time, not UTC) |
| `latitude` | number | Yes | Decimal degrees. Positive = North, Negative = South |
| `longitude` | number | Yes | Decimal degrees. Positive = East, Negative = West |
| `location_name` | string | No | Human-readable location name |
| `timezone` | string | Yes | IANA timezone (e.g., `Asia/Kolkata`, `America/New_York`, `Europe/London`) |
| `ayanamsa_type` | string | No | `LAHIRI` (default), `RAMAN`, or `KP` |
| `house_system` | string | No | `W` = Whole Sign (default), `P` = Placidus |

### Finding Timezone from Coordinates

If you don't know the IANA timezone, use the utility endpoint:

```
GET /api/v2/utils/timezone?latitude=28.6139&longitude=77.2090
```

Returns: `{"timezone": "Asia/Kolkata", "latitude": 28.6139, "longitude": 77.209}`

### Common Timezone Examples

| Region | Timezone |
|--------|----------|
| India | `Asia/Kolkata` |
| Sri Lanka | `Asia/Colombo` |
| Nepal | `Asia/Kathmandu` |
| US Eastern | `America/New_York` |
| US Central | `America/Chicago` |
| US Pacific | `America/Los_Angeles` |
| UK | `Europe/London` |
| Australia Eastern | `Australia/Sydney` |

---

## Health Check

### `GET /health`

Check if the engine is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "jyotish-engine",
  "version": "1.0.0",
  "environment": "development"
}
```

---

## Chart Generation

### `POST /api/v1/charts/generate`

Generate a natal (D1) birth chart.

**Request:**
```json
{
  "name": "Mohan",
  "birth_datetime": "1990-06-15T14:30:00",
  "latitude": 28.6139,
  "longitude": 77.2090,
  "location_name": "New Delhi",
  "timezone": "Asia/Kolkata"
}
```

**Response** (returns HTTP 201):
```json
{
  "chart_id": "uuid-string",
  "birth_data": { ... },
  "planetary_positions": {
    "Sun": {
      "planet": "Sun",
      "longitude": 60.28,
      "rashi": { "rashi_name": "Gemini", "rashi_lord": "Mercury", "degrees_in_rashi": 0.28 },
      "nakshatra": { "name": "Mrigashira", "lord": "Mars", "pada": 3 },
      "dignity": "Natural",
      "is_retrograde": false,
      "is_combusted": false,
      "house": 10
    },
    "Moon": { ... },
    "Mars": { ... },
    "Mercury": { ... },
    "Jupiter": { ... },
    "Venus": { ... },
    "Saturn": { ... },
    "Rahu": { ... },
    "Ketu": { ... }
  },
  "houses": { ... },
  "ascendant": { ... }
}
```

---

## Divisional Charts

### `POST /api/v1/divisional/calculate`

Calculate one or more divisional charts (D1 through D60).

**Request:**
```json
{
  "birth_data": {
    "name": "Mohan",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata"
  },
  "divisions": ["D1", "D9", "D10"]
}
```

If `divisions` is omitted, all available charts are calculated.

**Available divisions:** `D1`, `D2`, `D3`, `D7`, `D9`, `D10`, `D12`, `D16`, `D20`, `D24`, `D27`, `D60`

---

## Dasha Systems

### `POST /api/v1/dashas/vimshottari/calculate`

Calculate the full Vimshottari Dasha timeline.

**Request:**
```json
{
  "birth_data": {
    "name": "Mohan",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata"
  }
}
```

**Response includes:**
- `mahadasha_timeline` — List of major periods with start/end dates
- `current_period` — Which Mahadasha/Antardasha is active right now
- `complete_tree` — Full nested tree: Mahadasha → Antardasha → Pratyantardasha

### `POST /api/v1/dashas/yogini/calculate`

Calculate the 36-year Yogini Dasha cycle.

**Response includes:**
- `timeline` — Yogini periods with dates
- `current_period` — Active Yogini and sub-period
- `moon_nakshatra` — Basis for the calculation
- `starting_yogini` — Which Yogini the cycle begins with

### `POST /api/v1/dashas/chara/calculate`

Calculate the Jaimini Chara Dasha (sign-based).

**Response includes:**
- `timeline` — Sign-based periods with variable durations
- `current_period` — Active dasha sign
- `direction` — Whether the dasha progresses forward or backward through the zodiac

### `POST /api/v1/dashas/kaal_chakra/calculate`

Calculate the Kaal Chakra Dasha.

**Response includes:**
- `timeline` — Period sequence
- `deha_sign` — Body/material sign
- `jeeva_sign` — Soul/consciousness sign
- `savya_apsavya` — Cycle direction
- `lions_leap` — Significant turning points

### `POST /api/v1/dashas/comprehensive`

Calculate ALL FOUR dasha systems in a single call.

**Response includes:**
- `vimshottari` — Full Vimshottari result
- `yogini` — Full Yogini result
- `chara` — Full Chara result
- `kaal_chakra` — Full Kaal Chakra result

### `GET /api/v1/dashas/vimshottari-on-date`

Query the Vimshottari dasha for a specific date.

**Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| `birth_date` | string | Birth date (YYYY-MM-DD) |
| `moon_longitude` | number | Moon's sidereal longitude |
| `target_date` | string | Date to query (YYYY-MM-DD) |

---

## Comprehensive Chart

### `POST /api/v1/comprehensive/generate`

The "everything" endpoint. Returns a complete chart with all calculations in a single response.

**Request:**
```json
{
  "name": "Mohan",
  "birth_datetime": "1990-06-15T14:30:00",
  "latitude": 28.6139,
  "longitude": 77.2090,
  "location_name": "New Delhi",
  "timezone": "Asia/Kolkata",
  "include_dasha_systems": ["vimshottari", "yogini", "chara", "kaal_chakra"],
  "include_kp": true,
  "include_nadi": true,
  "include_varshaphal": false,
  "varshaphal_year": 2026
}
```

**Optional parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `include_dasha_systems` | list | All 4 | Which dashas to include |
| `include_charts` | list | All | Which divisional charts to include |
| `include_kp` | bool | `true` | Include KP analysis |
| `include_nadi` | bool | `true` | Include Nadi analysis |
| `include_varshaphal` | bool | `false` | Include annual chart |
| `varshaphal_year` | int | Current year | Year for Varshaphal |

**Response:** A large JSON object (50-200 KB) containing all calculated modules.

### `POST /api/v1/comprehensive/generate/download`

Same as above but formatted as a downloadable JSON file (v2.1 format optimized for AI consumption).

### `GET /api/v1/comprehensive/schema`

Returns the JSON schema describing the comprehensive response format.

### `POST /api/v1/comprehensive/validate`

Validate birth data before running calculations. Returns any errors with the input.

---

## Yogas and Doshas

### `POST /api/v1/yogas/detect-all`

Detect all yogas (benefic combinations) and doshas (afflictions).

**Request:** Standard birth data (flat fields, not nested).

**Response includes:**
- `beneficial_yogas` — List of positive yogas with descriptions
- `malefic_doshas` — List of doshas with severity
- `mixed_combinations` — Yogas that can go either way

### `POST /api/v1/yogas/doshas`

Detect doshas only (with remedies).

### `POST /api/v1/yogas/doshas/manglik`

Manglik (Kuja Dosha) analysis only.

**Response includes:**
- Whether Manglik Dosha is present
- From which houses Mars causes the dosha
- Cancellation conditions (if any)
- Severity level

### `POST /api/v1/yogas/doshas/kaal-sarp`

Kaal Sarp Dosha analysis (12 types).

### `POST /api/v1/yogas/doshas/putra`

Putra Dosha (children-related) analysis.

---

## Ashtakavarga

### `POST /api/v1/ashtakavarga/calculate`

Calculate Bhinna and Sarva Ashtakavarga tables.

**Request:**
```json
{
  "birth_data": {
    "name": "Mohan",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata"
  }
}
```

**Response includes:**
- `bhinna_ashtakavarga` — Per-planet scores (Sun through Saturn) across all 12 signs
- `sarvashtakavarga` — Combined total for each sign (0-56 range)

---

## Transits

### `POST /api/v1/transits/current`

Calculate current planetary transits relative to the natal chart.

**Request:**
```json
{
  "birth_datetime": "1990-06-15T14:30:00",
  "latitude": 28.6139,
  "longitude": 77.2090,
  "timezone": "Asia/Kolkata",
  "transit_date": "2026-03-07"
}
```

**Optional parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `transit_date` | string | Date for transit calculation (default: today) |
| `transit_time` | string | Time for transit calculation |
| `transit_latitude` | number | Current location latitude (for relocation) |
| `transit_longitude` | number | Current location longitude |

**Response includes:**
- Current planetary positions
- Aspects to natal planets
- House transits
- Key themes and recommendations

### `POST /api/v1/transits/future`

Forecast future transits (up to 2 years ahead).

**Response includes:**
- Upcoming sign changes
- Retrograde periods
- Major planetary aspects
- Monthly theme summaries

### `GET /api/v1/transits/extended`

Extended transit windows (540 days) for slow-moving planets (Jupiter, Saturn, Rahu, Ketu).

---

## KP Astrology

### `POST /api/v1/kp/calculate`

Full KP (Krishnamurti Paddhati) analysis.

**Request:**
```json
{
  "name": "Mohan",
  "birth_datetime": "1990-06-15T14:30:00",
  "latitude": 28.6139,
  "longitude": 77.2090,
  "timezone": "Asia/Kolkata",
  "include_cusps": true,
  "include_ruling_planets": true,
  "include_significators": true
}
```

**Response includes:**
- Placidus house cusps with sub-lords
- Planet-wise significators
- Ruling planets at the current moment

### `POST /api/v1/kp/sub-lord-query`

Look up the sub-lord for a specific cusp.

### `POST /api/v1/kp/event-query`

Analyze event promises using KP significator chains.

---

## Jaimini Astrology

### `POST /api/v1/jaimini/`

Jaimini-specific calculations.

**Response includes:**
- Chara Karakas (Atmakaraka through Gnatikaraka)
- Arudha Padas for all 12 houses
- Karakamsha analysis
- Upapada Lagna

---

## Nadi Astrology

### `POST /api/v1/nadi/calculate`

Nadi astrological analysis with signification chains and karmic patterns.

---

## Panchanga

### `POST /api/v1/panchang/calculate`

Calculate Panchanga for the birth date and current date.

**Request:**
```json
{
  "birth_data": {
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 6.9271,
    "longitude": 79.8612,
    "timezone": "Asia/Colombo"
  }
}
```

**Response includes:**
- **Tithi** — Lunar day with phase percentage
- **Nakshatra** — Current Moon nakshatra
- **Yoga** — Sun-Moon combination (27 types)
- **Karana** — Half-tithi (11 types)
- **Vara** — Weekday and ruling planet
- **Sunrise/Sunset** — For the given location
- **Rahu Kaal** — Inauspicious period
- **Abhijit Muhurtha** — Most auspicious time

---

## Varshaphal

### `POST /api/v1/varshaphal/calculate`

Calculate Solar Return (annual) chart.

**Request:**
```json
{
  "birth_data": {
    "name": "Mohan",
    "birth_datetime": "1990-06-15T14:30:00",
    "latitude": 28.6139,
    "longitude": 77.2090,
    "timezone": "Asia/Kolkata"
  },
  "varshaphal_year": 2026
}
```

**Response includes:**
- Varshaphal (Solar Return) chart positions
- Muntha position and house
- Varshesh (year lord)
- Tajaka aspects
- Year-specific predictions

---

## Utilities

### `GET /api/v2/utils/timezone`

Look up the IANA timezone for a geographic coordinate.

**Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| `latitude` | number | Decimal degrees |
| `longitude` | number | Decimal degrees |

**Example:**
```
GET /api/v2/utils/timezone?latitude=28.6139&longitude=77.2090
```

**Response:**
```json
{
  "timezone": "Asia/Kolkata",
  "latitude": 28.6139,
  "longitude": 77.209
}
```

---

## Error Responses

All endpoints return standard HTTP error codes:

| Code | Meaning |
|------|---------|
| `200` | Success |
| `201` | Created (chart generation) |
| `400` | Bad request — invalid input data |
| `404` | Endpoint not found |
| `422` | Validation error — missing or incorrect fields |
| `500` | Server error — calculation failed |

**Validation error format:**
```json
{
  "detail": [
    {
      "type": "missing",
      "loc": ["body", "birth_data"],
      "msg": "Field required"
    }
  ]
}
```

---

## Rate Limits

There are **no rate limits** on the open source version. The engine will handle as many requests as your hardware can process. With the default multi-worker setup, it can handle dozens of concurrent chart calculations.

---

## Tips for Using the API

1. **Start with the Swagger UI** at [http://localhost:4200/docs](http://localhost:4200/docs) — it lets you try every endpoint interactively.

2. **Use the comprehensive endpoint** if you want everything. It's more efficient than calling 10 separate endpoints.

3. **Birth time matters a lot.** Even a few minutes can change the Ascendant, house placements, and divisional charts. Always use the most accurate birth time available.

4. **Always use IANA timezones** (like `Asia/Kolkata`), never UTC offsets (like `+05:30`). The engine handles DST and historical timezone changes automatically.

5. **The timezone utility** (`GET /api/v2/utils/timezone`) is your friend if you only have coordinates.
