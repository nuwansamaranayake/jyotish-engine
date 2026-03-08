# Vedic Astrology Calculations Guide

This document explains **what** Jyotish Engine calculates and **what it means**. It's written for astrology students and practitioners who want to understand the output, not just programmers.

---

## Table of Contents

1. [The Birth Chart (D1 / Rasi Chart)](#1-the-birth-chart-d1--rasi-chart)
2. [Divisional Charts (Vargas)](#2-divisional-charts-vargas)
3. [Dasha Systems (Timing)](#3-dasha-systems-timing)
4. [Ashtakavarga (Transit Strength)](#4-ashtakavarga-transit-strength)
5. [Shadbala (Planetary Strength)](#5-shadbala-planetary-strength)
6. [Yogas and Doshas](#6-yogas-and-doshas)
7. [KP Astrology (Krishnamurti Paddhati)](#7-kp-astrology-krishnamurti-paddhati)
8. [Jaimini Astrology](#8-jaimini-astrology)
9. [Nadi Astrology](#9-nadi-astrology)
10. [Transits (Gochara)](#10-transits-gochara)
11. [Panchanga (Daily Almanac)](#11-panchanga-daily-almanac)
12. [Varshaphal (Annual Chart)](#12-varshaphal-annual-chart)
13. [Technical Notes](#13-technical-notes)

---

## 1. The Birth Chart (D1 / Rasi Chart)

The birth chart (also called the Rasi chart or D1 chart) is the foundation of Vedic astrology. It's a map of where all the planets were in the sky at the exact moment of your birth, as seen from your birth place.

### What it shows

- **9 Planets (Grahas):** Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu (North Node), Ketu (South Node)
- **12 Signs (Rashis):** Aries through Pisces
- **12 Houses (Bhavas):** Each house governs different life areas
- **Ascendant (Lagna):** The sign rising on the eastern horizon at birth

### For each planet, you get

| Field | What It Means |
|-------|--------------|
| **Rashi** | Which zodiac sign the planet is in (e.g., "Gemini") |
| **Rashi Lord** | The ruler of that sign (e.g., Mercury rules Gemini) |
| **House** | Which life area the planet influences (1-12) |
| **Nakshatra** | The lunar mansion — a finer 27-part division of the zodiac |
| **Nakshatra Pada** | Quarter of the nakshatra (1-4) — even finer precision |
| **Nakshatra Lord** | The ruling planet of that nakshatra |
| **Longitude** | Exact degree position (0-360) for precision work |
| **Degrees in Rashi** | How far into the sign (0-30 degrees) |
| **Dignity** | Exalted, Own Sign, Friendly, Neutral, Enemy, or Debilitated |
| **Retrograde** | Whether the planet appears to be moving backward |
| **Combustion** | Whether the planet is too close to the Sun (weakened) |
| **Speed** | Degrees per day — fast planets are stronger |

### The 12 Houses and What They Govern

| House | Sanskrit | Area of Life |
|-------|----------|-------------|
| 1st | Tanu | Self, body, personality, appearance |
| 2nd | Dhana | Wealth, family, speech, food |
| 3rd | Sahaja | Siblings, courage, short travels, communication |
| 4th | Sukha | Mother, home, vehicles, education, happiness |
| 5th | Putra | Children, intelligence, creativity, past-life merit |
| 6th | Ripu | Enemies, disease, debts, service, daily work |
| 7th | Kalatra | Spouse, partnerships, business, public dealings |
| 8th | Mrityu | Longevity, transformation, hidden matters, inheritance |
| 9th | Dharma | Father, luck, religion, higher learning, long journeys |
| 10th | Karma | Career, status, authority, public reputation |
| 11th | Labha | Gains, income, elder siblings, hopes and wishes |
| 12th | Vyaya | Losses, expenses, foreign lands, spirituality, moksha |

---

## 2. Divisional Charts (Vargas)

Divisional charts are "zoomed in" views of specific life areas. They divide each sign into smaller parts to reveal deeper patterns. The birth chart (D1) gives the big picture; divisional charts show the details.

### Available Divisional Charts

| Chart | Name | Division | What It Shows |
|-------|------|----------|--------------|
| **D1** | Rasi | 1 (base chart) | Overall life and personality |
| **D2** | Hora | 2 parts per sign | Wealth and financial prosperity |
| **D3** | Drekkana | 3 parts per sign | Siblings, courage, and initiative |
| **D7** | Saptamsha | 7 parts per sign | Children and progeny |
| **D9** | Navamsha | 9 parts per sign | Marriage, dharma, and spiritual path — **the most important divisional chart** |
| **D10** | Dashamsha | 10 parts per sign | Career, profession, and public life |
| **D12** | Dwadasamsha | 12 parts per sign | Parents and ancestry |
| **D16** | Shodasamsha | 16 parts per sign | Vehicles, comforts, and happiness |
| **D20** | Vimshamsha | 20 parts per sign | Spiritual life and upasana (worship) |
| **D24** | Chaturvimshamsha | 24 parts per sign | Education and learning |
| **D27** | Nakshatramsha | 27 parts per sign | Strengths and weaknesses |
| **D60** | Shashtiamsha | 60 parts per sign | Past-life karma — the finest division. Even a few minutes of birth time changes this chart. |

### Why Navamsha (D9) is Special

The D9 chart is often called the "chart of dharma and marriage." Classical texts say:
- If a planet is strong in D1 but weak in D9, its results are mixed.
- If a planet is strong in both D1 and D9, its results are excellent.
- The D9 reveals the true strength of a planet — its inner potential.
- For marriage analysis, the D9 is as important as the D1.

---

## 3. Dasha Systems (Timing)

Dashas are the **timing systems** of Vedic astrology. While the birth chart shows *what* can happen, dashas show *when* it will happen. Each dasha period is ruled by a planet, and events related to that planet become activated during its period.

### 3.1 Vimshottari Dasha

The most widely used system. A 120-year cycle based on the Moon's nakshatra at birth.

**How it works:**
- Your Moon's nakshatra determines which planet's dasha you were born into
- Each planet rules a fixed number of years (Sun=6, Moon=10, Mars=7, Rahu=18, Jupiter=16, Saturn=19, Mercury=17, Ketu=7, Venus=20)
- The total is 120 years

**Three levels of periods:**
| Level | Name | Duration | Use |
|-------|------|----------|-----|
| 1 | Mahadasha | 6-20 years | Major life theme |
| 2 | Antardasha (Bhukti) | Months to years | Sub-theme within the major period |
| 3 | Pratyantardasha | Weeks to months | Fine-tuning of timing |

**Example:** If you're running Saturn Mahadasha / Mercury Antardasha, Saturn themes (career, discipline, delays) dominate, but Mercury themes (communication, business, intellect) color this specific sub-period.

### 3.2 Yogini Dasha

A shorter 36-year cycle using 8 Yoginis (divine feminine energies). Useful for confirming Vimshottari results.

**The 8 Yoginis and their planets:**
| Yogini | Planet | Years |
|--------|--------|-------|
| Mangala | Moon | 1 |
| Pingala | Sun | 2 |
| Dhanya | Jupiter | 3 |
| Bhramari | Mars | 4 |
| Bhadrika | Mercury | 5 |
| Ulka | Saturn | 6 |
| Siddha | Venus | 7 |
| Sankata | Rahu | 8 |

### 3.3 Chara Dasha (Jaimini)

A sign-based dasha system from the Jaimini school. Instead of planets ruling periods, **entire signs** rule periods.

**Key differences from Vimshottari:**
- Based on signs, not planets
- Variable duration per sign (depends on the sign lord's position)
- Uses Jaimini Karakas (see section 8)
- Good for confirming life events that Vimshottari also shows

### 3.4 Kaal Chakra Dasha

A nakshatra-based system with unique features:

- **Deha sign:** Represents the physical body and material life
- **Jeeva sign:** Represents the soul and consciousness
- **Savya/Apsavya:** Whether the cycle moves clockwise or counter-clockwise
- **Lion's Leap:** Special jumps in the cycle that mark significant life turning points
- **Reorientation:** Directional changes in the cycle

This is considered one of the most powerful but complex timing systems in Vedic astrology.

---

## 4. Ashtakavarga (Transit Strength)

Ashtakavarga is a **scoring system** that tells you how strong or weak a planet will be when it transits through a particular sign. It helps predict *which transits will actually deliver results*.

### How it works

Each planet (Sun through Saturn) gives either a benefic point (1) or a malefic point (0) to each of the 12 signs. The contributions come from 8 sources: 7 planets + the Ascendant. This creates a grid of scores.

### Two types

| Type | What It Shows |
|------|--------------|
| **Bhinna Ashtakavarga (BAV)** | Individual planet's score per sign (0-8 points). A planet transiting a sign where it has 4+ points gives good results. |
| **Sarvashtakavarga (SAV)** | Total score per sign from all planets combined (0-56 points). Signs scoring 28+ are generally favorable for transits. |

### Practical Use

When Saturn transits Capricorn and your SAV for Capricorn is 32 — that's above average, so Saturn's effects will be more manageable. If SAV is 22 — below average — expect more challenges during that transit.

---

## 5. Shadbala (Planetary Strength)

Shadbala means "six strengths." It's a comprehensive system for measuring how strong each planet is in your chart. A strong planet delivers its results more effectively.

### The Six Strengths

| Strength | Sanskrit | What It Measures |
|----------|----------|-----------------|
| 1. Positional | Sthana Bala | Strength from sign placement (exaltation, own sign, etc.) |
| 2. Directional | Dig Bala | Strength from house position (Jupiter in 1st, Saturn in 7th, etc.) |
| 3. Temporal | Kala Bala | Strength from time of birth (day/night, month, year) |
| 4. Motional | Chesta Bala | Strength from speed and retrograde status |
| 5. Natural | Naisargika Bala | Inherent strength of the planet (Sun is strongest, Saturn is weakest) |
| 6. Aspectual | Drig Bala | Strength gained or lost from aspects of other planets |

The total Shadbala is expressed in **Rupas** (units). Each planet has a minimum required Rupa value. Above the minimum = strong. Below = weak.

---

## 6. Yogas and Doshas

**Yogas** are special planetary combinations that indicate specific results. **Doshas** are afflictions that cause difficulties.

### Important Yogas

| Yoga | Formed By | What It Indicates |
|------|-----------|------------------|
| **Gajakesari** | Jupiter in a kendra (1,4,7,10) from Moon | Intelligence, wealth, and good reputation |
| **Raja Yoga** | Lords of kendra and trikona houses combine | Power, authority, high status |
| **Dhana Yoga** | Lords of wealth houses (2,5,9,11) combine | Financial prosperity |
| **Pancha Mahapurusha** | Mars/Mercury/Jupiter/Venus/Saturn in own/exalted sign in kendra | Exceptional qualities (5 types) |
| **Budha-Aditya** | Sun-Mercury conjunction | Intelligence and communication skills |
| **Chandra-Mangala** | Moon-Mars conjunction or aspect | Wealth through enterprise |

### Important Doshas

| Dosha | Formed By | What It Indicates |
|-------|-----------|------------------|
| **Manglik (Kuja Dosha)** | Mars in houses 1, 2, 4, 7, 8, or 12 | Challenges in marriage; needs matching |
| **Kaal Sarp Dosha** | All planets between Rahu and Ketu | Karmic restrictions and sudden events |
| **Pitra Dosha** | Sun afflicted by Rahu/Saturn in 9th house | Ancestral karma affecting current life |
| **Putra Dosha** | 5th house/lord afflicted | Difficulties related to children |

> **Note:** Many doshas have cancellation conditions (bhanga). The engine checks for these cancellations and reports them.

---

## 7. KP Astrology (Krishnamurti Paddhati)

KP is a modern system developed by Prof. K.S. Krishnamurti. It uses the Placidus house system and a unique "sub-lord" concept for precise predictions.

### Key Concepts

| Concept | Explanation |
|---------|-------------|
| **Placidus Cusps** | Unequal house divisions based on time and latitude. More precise than whole sign houses for KP work. |
| **Sub-Lord** | Each nakshatra is divided into 9 sub-parts. The sub-lord of a cusp determines whether that house gives results or not. |
| **Significators** | Planets that signify (activate) a particular house. Found through planet → star lord → sub-lord chains. |
| **Ruling Planets** | Planets active at the moment of judgment. Used to confirm timing. |

### What the engine returns

- All 12 cuspal sub-lords
- Planet-wise significators for each house
- KP pointer tables for event analysis

---

## 8. Jaimini Astrology

Jaimini is a parallel system to Parashara (classical Vedic astrology). It uses different techniques for prediction.

### Key Concepts

| Concept | Explanation |
|---------|-------------|
| **Chara Karakas** | Variable significators based on degree. The planet at the highest degree becomes Atmakaraka (soul significator). |
| **Atmakaraka** | The planet with the highest degree — represents the soul's desire in this life. |
| **Amatya Karaka** | Second highest degree — represents career and profession. |
| **Darakaraka** | Lowest degree — represents the spouse. |
| **Arudha Padas** | "Image" or external perception of each house. Arudha Lagna (AL) = how the world sees you. |
| **Karakamsha** | The sign where Atmakaraka sits in the Navamsha (D9). Crucial for spiritual and career analysis. |
| **Upapada Lagna** | Arudha of the 12th house — important for marriage. |

---

## 9. Nadi Astrology

Nadi astrology uses unique signification rules where each planet carries specific meanings based on the houses it rules and the houses it connects with. The engine provides Nadi-style analysis showing:

- Planet-house signification chains
- Karmic connection patterns
- Event signatures based on Nadi rules

---

## 10. Transits (Gochara)

Transits show where the planets are **right now** (or on any given date) relative to your birth chart.

### What the engine calculates

- Current positions of all 9 planets
- Which natal houses they're transiting
- Aspects to natal planets
- Transit compatibility with your Ashtakavarga scores
- Future sign changes, retrograde periods, and significant dates
- Monthly themes for forecast planning

### Slow Planets Matter Most

Jupiter (changes sign roughly every year), Saturn (every 2.5 years), and Rahu/Ketu (every 1.5 years) create the major background themes. Fast planets (Moon, Sun, Mercury, Venus) create short-term triggers.

---

## 11. Panchanga (Daily Almanac)

Panchanga (literally "five limbs") is the Vedic daily calendar. It tells you the quality of any given day.

### The Five Limbs

| Limb | Sanskrit | What It Shows |
|------|----------|--------------|
| 1. Day | Vara | Day of the week and its ruling planet |
| 2. Lunar Day | Tithi | Phase of the Moon (30 tithis per lunar month) |
| 3. Lunar Mansion | Nakshatra | Which of the 27 nakshatras the Moon is in |
| 4. Yoga | Yoga | Sun-Moon angular relationship (27 types) |
| 5. Half-Day | Karana | Half of a tithi (11 types) |

### Additional Information

- **Sunrise and Sunset** for the given location
- **Rahu Kaal** — inauspicious time period each day
- **Yamaghanta** — another inauspicious period
- **Abhijit Muhurtha** — the most auspicious time of the day (around solar noon)

---

## 12. Varshaphal (Annual Chart)

Varshaphal (also called Solar Return or Tajaka) is the chart cast for the exact moment the Sun returns to its birth position each year. It shows the themes for that specific year.

### What the engine calculates

| Element | Meaning |
|---------|---------|
| **Muntha** | A sensitive point that moves one sign per year. Its house position shows the year's focus. |
| **Varshesh** | Year lord — the most influential planet for that year. |
| **Tajaka Aspects** | Special aspects used only in Varshaphal (different from natal aspects). |
| **Sahams** | Arabic Parts / Lots — special sensitive points for specific topics (wealth, marriage, etc.). |

---

## 13. Technical Notes

### Ayanamsa

The Ayanamsa is the difference between the Tropical zodiac (used in Western astrology) and the Sidereal zodiac (used in Vedic astrology).

- **Default: Lahiri (Chitrapaksha)** — the most commonly used ayanamsa, officially adopted by the Indian government
- **Raman** — developed by B.V. Raman, slightly different from Lahiri
- **KP** — used specifically in KP astrology, very close to Lahiri

The ayanamsa affects ALL planetary positions. Changing it shifts every planet by a fixed amount (currently about 24 degrees).

### House System

- **Whole Sign Houses (default):** Each sign = one house. Simple, traditional, and used by most classical texts.
- **Placidus Houses (for KP):** Unequal houses based on time and latitude. Automatically computed alongside Whole Sign for KP analysis.

### Swiss Ephemeris

All planetary calculations are powered by the **Swiss Ephemeris**, the gold standard for astronomical accuracy. It provides positions accurate to arc-seconds, covering thousands of years.

### Timezone Handling

The engine uses IANA timezone identifiers (like `Asia/Kolkata`, `America/New_York`) and handles:
- Daylight Saving Time (DST) transitions
- Historical timezone changes
- War time adjustments
- Coordinate-based timezone resolution

> **Important:** Always use the timezone that was in effect at the birth place and time. The engine handles the conversion to UTC internally.
