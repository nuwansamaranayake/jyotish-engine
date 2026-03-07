"""
Mrityu Bhaga Service

Service for Mrityu Bhaga calculations and analysis.

RESEARCH NOTE (February 2026):
================================
Internal research review found that Mrityu Bhaga should be treated as a
LOW-WEIGHT supplementary indicator:

1. DEGREE TABLE DISAGREEMENT: At least 3 competing Moon tables exist
   (Phaladīpikā, Jātaka Pārijāta, Sārāvalī) with significant differences.
   Our implementation uses one table but the "correct" degrees are disputed.

2. EMPIRICAL EVIDENCE: Only 2 small studies exist (diabetes n≈200, cancer
   n=100), both without controls, published in non-peer-reviewed venues.

3. CLASSICAL CONTEXT: Praśna Mārga explicitly instructs balancing multiple
   yogas — MB is never presented as a standalone indicator.

4. BIRTH TIME SENSITIVITY: MB windows are ~1° wide. For the Ascendant,
   small time errors shift degrees rapidly, making classification unstable.

RECOMMENDED USAGE:
- Weight: 5-15% of total health evidence
- Gating: Only apply when other arishta/maraka indicators are elevated
- Domain: Health/longevity ONLY — no career, relationship, or financial use
- Language: Gentle awareness, never alarming predictions

See: Mrityu_Bhaga_in_Vedic_Astrology_Sources_Methods_Evidence_and_AI_Weighting.pdf
"""

from typing import Dict, List
from datetime import datetime

from src.models.mrityu_bhaga import (
    MrityuBhagaAnalysis, AffectedPlanet, MrityuBhagaChartAnalysis,
    MrityuBhagaProximity, MrityuBhagaSeverity
)


class MrityuBhagaService:
    """Service for Mrityu Bhaga calculations"""
    
    # Traditional Mrityu Bhaga degrees for each sign
    MRITYU_BHAGA_DEGREES = {
        'Aries': 26.0,
        'Taurus': 12.0,
        'Gemini': 13.0,
        'Cancer': 25.0,
        'Leo': 24.0,
        'Virgo': 11.0,
        'Libra': 26.0,
        'Scorpio': 14.0,
        'Sagittarius': 13.0,
        'Capricorn': 25.0,
        'Aquarius': 4.0,
        'Pisces': 12.0
    }
    
    # Zodiac signs
    SIGNS = [
        'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
        'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
    ]
    
    # Planet health significations (health domain ONLY — per research recommendation)
    PLANET_SIGNIFICATIONS = {
        'Sun': 'vitality, heart, bones, constitution',
        'Moon': 'emotional wellbeing, sleep, fluid balance',
        'Mars': 'physical energy, blood, inflammation',
        'Mercury': 'nervous system, skin, respiratory',
        'Jupiter': 'liver, metabolism, fat balance',
        'Venus': 'reproductive health, kidneys',
        'Saturn': 'joints, bones, chronic conditions, longevity',
        'Rahu': 'general health awareness',
        'Ketu': 'digestive health, immune system'
    }
    
    def analyze_chart(
        self,
        planets: List[Dict],
        orb: float = 1.0,
        chart_id: str = None
    ) -> MrityuBhagaChartAnalysis:
        """
        Complete Mrityu Bhaga analysis for chart.
        
        Args:
            planets: List of planet dictionaries with 'name' and 'longitude'
            orb: Orb in degrees (default 1.0°)
            chart_id: Optional chart identifier
            
        Returns:
            Complete Mrityu Bhaga analysis
        """
        
        # Analyze each planet
        all_analyses = {}
        affected_planets = []
        
        for planet in planets:
            analysis = self._analyze_planet(
                planet['name'],
                planet['longitude'],
                orb
            )
            
            all_analyses[planet['name']] = analysis
            
            if analysis.is_on_mrityu_bhaga:
                affected = AffectedPlanet(
                    planet=planet['name'],
                    sign=analysis.sign,
                    proximity=analysis.proximity,
                    severity=analysis.severity,
                    interpretation=self._interpret_planet(planet['name'], analysis),
                    remedies=self._get_remedies(planet['name'])
                )
                affected_planets.append(affected)
        
        # Overall assessment
        overall_severity = self._calculate_overall_severity(affected_planets)
        caution_areas = self._identify_caution_areas(affected_planets)
        timing_guidance = self._generate_timing_guidance(affected_planets)
        remedial_measures = self._generate_remedial_measures(affected_planets)
        
        return MrityuBhagaChartAnalysis(
            chart_id=chart_id,
            all_planets=all_analyses,
            affected_planets=affected_planets,
            count=len(affected_planets),
            overall_severity=overall_severity,
            caution_areas=caution_areas,
            timing_guidance=timing_guidance,
            remedial_measures=remedial_measures,
            metadata={
                'calculated_at': datetime.utcnow().isoformat(),
                'orb_used': orb,
                'methodology': 'Brihat Parashara Hora Shastra (Classical)'
            }
        )
    
    def _analyze_planet(
        self,
        planet_name: str,
        longitude: float,
        orb: float
    ) -> MrityuBhagaAnalysis:
        """Analyze single planet for Mrityu Bhaga"""
        sign_num = int(longitude / 30)
        sign = self.SIGNS[sign_num]
        degree_in_sign = longitude % 30
        mrityu_degree = self.MRITYU_BHAGA_DEGREES[sign]
        
        distance = abs(degree_in_sign - mrityu_degree)
        
        # Determine proximity and severity
        if distance < 0.5:
            proximity = MrityuBhagaProximity.EXACT
            severity = MrityuBhagaSeverity.CRITICAL
            is_on = True
            orb_used = 0.5
        elif distance <= orb:
            proximity = MrityuBhagaProximity.CLOSE
            severity = MrityuBhagaSeverity.HIGH
            is_on = True
            orb_used = orb
        elif distance <= orb * 2:
            # MODERATE proximity - only mark as "on" if within orb
            proximity = MrityuBhagaProximity.MODERATE
            severity = MrityuBhagaSeverity.MEDIUM
            is_on = False  # Not technically "on" Mrityu Bhaga, just moderate distance
            orb_used = orb * 2
        else:
            proximity = MrityuBhagaProximity.NOT_APPLICABLE
            severity = MrityuBhagaSeverity.NONE
            is_on = False
            orb_used = None
        
        return MrityuBhagaAnalysis(
            planet=planet_name,
            sign=sign,
            planet_degree_in_sign=round(degree_in_sign, 2),
            mrityu_bhaga_degree=mrityu_degree,
            distance=round(distance, 2),
            proximity=proximity,
            severity=severity,
            orb=orb_used,
            is_on_mrityu_bhaga=is_on,
            absolute_longitude=longitude
        )
    
    def _interpret_planet(
        self,
        planet: str,
        analysis: MrityuBhagaAnalysis
    ) -> str:
        """
        Interpret Mrityu Bhaga placement.

        IMPORTANT: Classical sources disagree on exact degrees. Multiple competing
        tables exist. Empirical validation is weak. This is a LOW-WEIGHT supplementary
        indicator, not a primary predictor. Language must be gentle and non-alarming.
        Health domain ONLY — no career, relationship, or financial interpretations.
        """
        sign = analysis.sign

        # Health-only interpretations with gentle, non-alarming language
        base_interpretations = {
            'Sun': f"Sun near a classically sensitive degree in {sign}. General vitality awareness may be beneficial — consider regular health checkups.",
            'Moon': f"Moon near a classically sensitive degree in {sign}. Emotional wellbeing practices like meditation or adequate rest may be supportive.",
            'Mars': f"Mars near a classically sensitive degree in {sign}. Maintaining awareness of physical safety and managing stress constructively can be helpful.",
            'Mercury': f"Mercury near a classically sensitive degree in {sign}. Supporting nervous system health through balanced routines may be beneficial.",
            'Jupiter': f"Jupiter near a classically sensitive degree in {sign}. Liver and metabolic health awareness can be supportive.",
            'Venus': f"Venus near a classically sensitive degree in {sign}. Reproductive and kidney health awareness may be beneficial.",
            'Saturn': f"Saturn near a classically sensitive degree in {sign}. Joint and bone health maintenance through appropriate exercise can be supportive.",
            'Rahu': f"Rahu near a classically sensitive degree in {sign}. General health awareness and avoiding unnecessary risks may be beneficial.",
            'Ketu': f"Ketu near a classically sensitive degree in {sign}. Digestive and immune system awareness can be supportive."
        }

        base = base_interpretations.get(
            planet,
            f"{planet} near a classically sensitive degree in {sign}. General health awareness is recommended."
        )

        # Add distance context — closer is more relevant but NEVER alarming
        if analysis.proximity == MrityuBhagaProximity.EXACT:
            return f"{base} This is a close proximity, adding minor emphasis to this awareness."
        elif analysis.proximity == MrityuBhagaProximity.CLOSE:
            return base
        else:
            return f"{base} The proximity is moderate, so this is a minor background factor."
    
    def _get_remedies(self, planet: str) -> List[str]:
        """Get traditional remedies for Mrityu Bhaga"""
        specific_remedies = {
            'Sun': [
                "Offer water to Sun at sunrise",
                "Donate wheat, jaggery on Sunday",
                "Mantra: Om Hraam Hreem Hraum Sah Suryaya Namah"
            ],
            'Moon': [
                "Offer milk to Shiva on Monday",
                "Donate white clothes, rice",
                "Mantra: Om Shraam Shreem Shraum Sah Chandraya Namah"
            ],
            'Mars': [
                "Hanuman Chalisa on Tuesday",
                "Donate red lentils, jaggery",
                "Mantra: Om Kraam Kreem Kraum Sah Bhaumaya Namah"
            ],
            'Mercury': [
                "Feed green vegetables to cows on Wednesday",
                "Donate green clothes, books",
                "Mantra: Om Braam Breem Braum Sah Budhaya Namah"
            ],
            'Jupiter': [
                "Worship Guru (teacher) on Thursday",
                "Donate yellow items, turmeric",
                "Mantra: Om Graam Greem Graum Sah Gurave Namah"
            ],
            'Venus': [
                "Offer white flowers to Goddess on Friday",
                "Donate white clothes, sugar",
                "Mantra: Om Draam Dreem Draum Sah Shukraya Namah"
            ],
            'Saturn': [
                "Oil lamp under Peepal tree on Saturday",
                "Feed crows, donate black items",
                "Mantra: Om Praam Preem Praum Sah Shanaischaraya Namah"
            ],
            'Rahu': [
                "Feed street dogs on Saturday",
                "Donate blue/black items",
                "Mantra: Om Bhraam Bhreem Bhraum Sah Rahave Namah"
            ],
            'Ketu': [
                "Feed birds on Thursday",
                "Donate multi-colored blanket",
                "Mantra: Om Sraam Sreem Sraum Sah Ketave Namah"
            ]
        }
        
        return specific_remedies.get(planet, [
            "Recite planetary mantra 108 times daily",
            "Wear gemstone for planet (after consultation)",
            "Donate items associated with planet on its day"
        ])
    
    def _calculate_overall_severity(
        self,
        affected: List[AffectedPlanet]
    ) -> MrityuBhagaSeverity:
        """Calculate overall chart severity"""
        if not affected:
            return MrityuBhagaSeverity.NONE
        
        critical = sum(1 for p in affected if p.severity == MrityuBhagaSeverity.CRITICAL)
        high = sum(1 for p in affected if p.severity == MrityuBhagaSeverity.HIGH)
        medium = sum(1 for p in affected if p.severity == MrityuBhagaSeverity.MEDIUM)
        
        # Overall severity assessment
        if critical >= 2:
            return MrityuBhagaSeverity.CRITICAL
        elif critical >= 1 or high >= 2:
            return MrityuBhagaSeverity.HIGH
        elif high >= 1 and len(affected) == 1:
            # Single planet with HIGH severity
            return MrityuBhagaSeverity.HIGH
        elif high >= 1 or medium >= 2:
            return MrityuBhagaSeverity.MEDIUM
        else:
            return MrityuBhagaSeverity.LOW
    
    def _identify_caution_areas(self, affected: List[AffectedPlanet]) -> List[str]:
        """Identify health areas for gentle awareness (health domain ONLY)"""
        planet_areas = {
            'Sun': 'General vitality, heart, bones',
            'Moon': 'Emotional wellbeing, sleep, fluid balance',
            'Mars': 'Physical safety, inflammation, blood pressure',
            'Mercury': 'Nervous system, skin, respiratory',
            'Jupiter': 'Liver, metabolism, weight management',
            'Venus': 'Reproductive health, kidneys',
            'Saturn': 'Joints, bones, chronic conditions',
            'Rahu': 'General health awareness',
            'Ketu': 'Digestive health, immune system'
        }

        return [planet_areas.get(p.planet, 'General health awareness') for p in affected]
    
    def _generate_timing_guidance(self, affected: List[AffectedPlanet]) -> str:
        """Generate gentle timing guidance (supplementary only)"""
        if not affected:
            return "No planets near classically sensitive degrees."

        severity_count = len(affected)

        if severity_count >= 3:
            return (
                "Several planets near classically sensitive degrees. "
                "General health awareness and regular checkups may be beneficial. "
                "Note: multiple classical texts disagree on exact degrees, "
                "so this is a gentle awareness flag, not a strong predictor."
            )
        elif severity_count == 2:
            return (
                "Two planets near classically sensitive degrees. "
                "Maintaining healthy routines and regular checkups can be supportive. "
                "This is a minor supplementary indicator."
            )
        else:
            return (
                "One planet near a classically sensitive degree. "
                "This is a minor background factor — general health awareness is sufficient."
            )
    
    def _generate_remedial_measures(
        self,
        affected: List[AffectedPlanet]
    ) -> List[str]:
        """Generate gentle supportive measures"""
        if not affected:
            return ["No specific measures needed."]

        measures = [
            "**General wellness**: Maintain regular health checkups and balanced routines",
            "**Supportive practice**: Maha Mrityunjaya Mantra is traditionally recommended for general wellbeing"
        ]

        # Add planet-specific (first remedy from each)
        for planet in affected[:3]:  # Limit to 3 for brevity
            if planet.remedies:
                measures.append(f"**For {planet.planet}**: {planet.remedies[0]}")

        return measures
    
    def get_reference_table(self) -> Dict:
        """Get complete Mrityu Bhaga reference table"""
        return {
            'mrityu_bhaga_degrees': self.MRITYU_BHAGA_DEGREES,
            'source': 'Multiple classical sources — tables disagree between texts',
            'note': 'Orb: ±1° is standard. Multiple degree tables exist (Phaladīpikā, Jātaka Pārijāta, Sārāvalī) with significant disagreements.',
            'usage': 'LOW-WEIGHT supplementary health awareness indicator only. Never as standalone predictor.',
            'interpretation': 'Gentle health awareness flag. Not a primary predictor. Empirical validation is weak.',
            'weight_guidance': '5-15% of total health evidence. Only mention when other health indicators are also present.'
        }
