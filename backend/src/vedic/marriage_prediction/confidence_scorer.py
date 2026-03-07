"""
Marriage Confidence Scoring Engine

5-Layer confidence scoring system (0-100 scale):
1. KP Layer (0-40 points) - Precision timing via cusp sub-lords
2. D9 Layer (0-25 points) - Navamsa dignity and strength
3. Jaimini Layer (-12 to +12) - UL, A7, Darakaraka analysis
4. Nadi Layer (-10 to +10) - Amsha analysis (Kalpavriksha, Pushkara, etc.)
5. Sahams Layer (-5 to +10) - Vivaha Saham and transit triggers

Aggregates multiple systems for comprehensive marriage potential assessment.
"""

import logging
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class ConfidenceLevel(Enum):
    """Marriage confidence levels."""
    VERY_HIGH = "Very High"
    GOOD = "Good"
    MODERATE = "Moderate"
    CHALLENGING = "Challenging"


@dataclass
class LayerScore:
    """Individual layer scoring result."""
    layer_name: str
    score: float
    max_score: float
    details: Dict
    interpretation: str


@dataclass
class MarriageConfidenceResult:
    """
    Complete marriage confidence analysis result.
    
    Provides multi-system consensus on marriage potential and timing.
    """
    # Overall Score
    total_confidence: float  # 0-100
    confidence_level: ConfidenceLevel
    verdict: str
    
    # Layer Breakdown
    kp_score: LayerScore
    d9_score: LayerScore
    jaimini_score: LayerScore
    nadi_score: LayerScore
    sahams_score: LayerScore
    
    # Badges
    badges: List[str]
    
    # Detailed Interpretation
    interpretation: str
    strengths: List[str]
    challenges: List[str]
    recommendations: List[str]


class MarriageConfidenceScorer:
    """
    Multi-system marriage confidence calculator.
    
    Integrates 5 different astrological systems to provide
    a comprehensive confidence score for marriage potential.
    """
    
    def __init__(self, chart_data: Dict):
        """
        Initialize with complete chart data.
        
        Args:
            chart_data: Dictionary containing:
                - kp: KP astrology data
                - charts: D1, D9, etc.
                - jaimini_special_points: UL, A7
                - nadi: Nadi analysis
                - sahams: Saham points (optional)
        """
        self.chart_data = chart_data
        self.kp_data = chart_data.get('kp', {})
        self.d1_chart = chart_data.get('charts', {}).get('d1_lagna', {})
        self.d9_chart = chart_data.get('charts', {}).get('d9_navamsa', {})
        self.jaimini = chart_data.get('jaimini_special_points', {})
        self.nadi_data = chart_data.get('nadi', {})
        
        logger.info("MarriageConfidenceScorer initialized")
    
    def calculate_confidence(self) -> MarriageConfidenceResult:
        """
        Calculate complete marriage confidence score.
        
        Returns:
            MarriageConfidenceResult with all analysis
        """
        logger.info("Calculating marriage confidence score")
        
        # Layer 1: KP Analysis (0-40)
        kp_score = self._calculate_kp_layer()
        
        # Layer 2: D9 Analysis (0-25)
        d9_score = self._calculate_d9_layer()
        
        # Layer 3: Jaimini Analysis (-12 to +12)
        jaimini_score = self._calculate_jaimini_layer()
        
        # Layer 4: Nadi Analysis (-10 to +10)
        nadi_score = self._calculate_nadi_layer()
        
        # Layer 5: Sahams Analysis (-5 to +10)
        sahams_score = self._calculate_sahams_layer()
        
        # Calculate total
        total = (
            kp_score.score +
            d9_score.score +
            jaimini_score.score +
            nadi_score.score +
            sahams_score.score
        )
        
        # Clamp to 0-100
        total = max(0.0, min(100.0, total))
        
        # Determine confidence level
        confidence_level = self._get_confidence_level(total)
        
        # Generate badges
        badges = self._generate_badges(kp_score, d9_score, jaimini_score, nadi_score, sahams_score)
        
        # Generate verdict
        verdict = self._generate_verdict(total, confidence_level)
        
        # Generate interpretation
        interpretation = self._generate_interpretation(
            total, kp_score, d9_score, jaimini_score, nadi_score, sahams_score
        )
        
        # Extract strengths and challenges
        strengths, challenges = self._analyze_factors(
            kp_score, d9_score, jaimini_score, nadi_score, sahams_score
        )
        
        # Generate recommendations
        recommendations = self._generate_recommendations(total, challenges)
        
        logger.info(f"Marriage confidence calculated: {total:.1f}/100 ({confidence_level.value})")
        
        return MarriageConfidenceResult(
            total_confidence=total,
            confidence_level=confidence_level,
            verdict=verdict,
            kp_score=kp_score,
            d9_score=d9_score,
            jaimini_score=jaimini_score,
            nadi_score=nadi_score,
            sahams_score=sahams_score,
            badges=badges,
            interpretation=interpretation,
            strengths=strengths,
            challenges=challenges,
            recommendations=recommendations
        )
    
    def _calculate_kp_layer(self) -> LayerScore:
        """
        Layer 1: KP Analysis (0-40 points).
        
        Analyzes 7th cusp sub-lord signification of houses 2, 7, 11.
        """
        score = 0.0
        details = {}
        
        if not self.kp_data:
            return LayerScore(
                layer_name="KP",
                score=0.0,
                max_score=40.0,
                details={'error': 'KP data not available'},
                interpretation="KP analysis not available"
            )
        
        try:
            # Get 7th cusp sub-lord
            cusps = self.kp_data.get('cusps', {})
            seventh_cusp = cusps.get('7', {})
            sub_lord = seventh_cusp.get('sub_lord', '')
            
            # Get significators
            significators = self.kp_data.get('significators', {})
            
            # Check if sub-lord signifies 2, 7, 11
            marriage_houses = ['2', '7', '11']
            signifies_count = 0
            
            for house in marriage_houses:
                house_sigs = significators.get('houses', {}).get(house, {})
                all_sigs = house_sigs.get('all_significators', [])
                if sub_lord in all_sigs:
                    signifies_count += 1
            
            # Scoring logic
            if signifies_count == 3:
                score = 40.0
                interpretation = f"7th cusp sub-lord {sub_lord} signifies all 3 houses (2,7,11) - Excellent marriage potential"
            elif signifies_count == 2:
                score = 30.0
                interpretation = f"7th cusp sub-lord {sub_lord} signifies 2 out of 3 houses - Good marriage potential"
            elif signifies_count == 1:
                score = 20.0
                interpretation = f"7th cusp sub-lord {sub_lord} signifies 1 out of 3 houses - Moderate potential"
            else:
                score = 0.0
                interpretation = f"7th cusp sub-lord {sub_lord} does not signify marriage houses - Challenging"
            
            # Bonus for significator strength
            significator_strength = seventh_cusp.get('significator_strength', 0)
            if significator_strength > 0:
                bonus = min(significator_strength * 2, 10.0)
                score += bonus
                interpretation += f" (Bonus +{bonus:.0f} for strong significators)"
            
            details = {
                'sub_lord': sub_lord,
                'signifies_houses': signifies_count,
                'signification': marriage_houses if signifies_count > 0 else [],
                'significator_strength': significator_strength
            }
            
        except Exception as e:
            logger.error(f"Error in KP layer: {e}")
            interpretation = f"KP analysis error: {e}"
        
        return LayerScore(
            layer_name="KP",
            score=min(score, 40.0),
            max_score=40.0,
            details=details,
            interpretation=interpretation
        )
    
    def _calculate_d9_layer(self) -> LayerScore:
        """
        Layer 2: D9 (Navamsa) Analysis (0-25 points).
        
        Analyzes D9 lagna lord, 7th lord, and Venus.
        """
        score = 0.0
        details = {}
        
        if not self.d9_chart:
            return LayerScore(
                layer_name="D9",
                score=0.0,
                max_score=25.0,
                details={'error': 'D9 chart not available'},
                interpretation="D9 analysis not available"
            )
        
        try:
            # D9 Lagna lord dignity (+0 to +5)
            d9_ascendant = self.d9_chart.get('ascendant_sign', '')
            # Placeholder: would get actual lord dignity
            lagna_lord_dignity = 'Neutral'  # Would be calculated
            if lagna_lord_dignity in ['Exalted', 'Own']:
                score += 5.0
            elif lagna_lord_dignity == 'Friend':
                score += 3.0
            
            # D9 7th lord dignity and placement (+0 to +10)
            # Placeholder: would analyze actual 7th lord
            seventh_lord_dignity = 'Neutral'
            if seventh_lord_dignity in ['Exalted', 'Own']:
                score += 7.0
            elif seventh_lord_dignity == 'Friend':
                score += 5.0
            
            # Venus in D9 (+0 to +10)
            planets = self.d9_chart.get('planets', [])
            venus_data = None
            for planet in planets:
                if planet.get('name') == 'Venus' or planet.get('planet') == 'Venus':
                    venus_data = planet
                    break
            
            if venus_data:
                venus_dignity = venus_data.get('dignity', 'Neutral')
                if venus_dignity == 'Exalted':
                    score += 10.0
                elif venus_dignity == 'Own':
                    score += 7.0
                elif venus_dignity == 'Friend':
                    score += 5.0
            
            details = {
                'd9_lagna_lord_dignity': lagna_lord_dignity,
                'd9_7th_lord_dignity': seventh_lord_dignity,
                'venus_dignity': venus_dignity if venus_data else 'Not found'
            }
            
            interpretation = f"D9 analysis: Score {score:.0f}/25. "
            if score >= 20:
                interpretation += "Excellent D9 support for marriage."
            elif score >= 15:
                interpretation += "Good D9 indicators."
            elif score >= 10:
                interpretation += "Moderate D9 support."
            else:
                interpretation += "D9 requires attention."
            
        except Exception as e:
            logger.error(f"Error in D9 layer: {e}")
            interpretation = f"D9 analysis error: {e}"
        
        return LayerScore(
            layer_name="D9",
            score=min(score, 25.0),
            max_score=25.0,
            details=details,
            interpretation=interpretation
        )
    
    def _calculate_jaimini_layer(self) -> LayerScore:
        """
        Layer 3: Jaimini Analysis (-12 to +12 points).
        
        Analyzes UL, A7, and Darakaraka.
        """
        score = 0.0
        details = {}
        
        if not self.jaimini:
            return LayerScore(
                layer_name="Jaimini",
                score=0.0,
                max_score=12.0,
                details={'error': 'Jaimini data not available'},
                interpretation="Jaimini analysis not available"
            )
        
        try:
            # UL analysis (+/- 6)
            upapada = self.jaimini.get('upapada_lagna', {})
            if upapada:
                ul_strength = upapada.get('strength_score', 50.0)
                if ul_strength >= 70:
                    score += 6.0
                elif ul_strength >= 60:
                    score += 4.0
                elif ul_strength >= 40:
                    score += 2.0
                elif ul_strength < 30:
                    score -= 3.0
            
            # A7 analysis (+/- 3)
            a7 = self.jaimini.get('a7_arudha', {})
            if a7:
                a7_strength = a7.get('strength_score', 50.0)
                if a7_strength >= 70:
                    score += 3.0
                elif a7_strength >= 50:
                    score += 1.0
                elif a7_strength < 30:
                    score -= 2.0
            
            # Darakaraka (DK) congruence (+/- 3)
            # Placeholder: would check if DK aligns with 7th lord
            dk_congruent = True  # Would be calculated
            if dk_congruent:
                score += 3.0
            
            details = {
                'ul_strength': upapada.get('strength_score') if upapada else None,
                'a7_strength': a7.get('strength_score') if a7 else None,
                'dk_congruent': dk_congruent
            }
            
            interpretation = f"Jaimini analysis: {'Positive' if score > 0 else 'Challenging' if score < 0 else 'Neutral'} ({score:+.0f}). "
            if score >= 8:
                interpretation += "Strong Jaimini support."
            elif score >= 4:
                interpretation += "Good Jaimini indicators."
            elif score <= -5:
                interpretation += "Jaimini challenges present."
            
        except Exception as e:
            logger.error(f"Error in Jaimini layer: {e}")
            interpretation = f"Jaimini analysis error: {e}"
        
        return LayerScore(
            layer_name="Jaimini",
            score=max(-12.0, min(score, 12.0)),
            max_score=12.0,
            details=details,
            interpretation=interpretation
        )
    
    def _calculate_nadi_layer(self) -> LayerScore:
        """
        Layer 4: Nadi Analysis (-10 to +10 points).
        
        Analyzes special amshas on Venus, 7th lord, and DK.
        """
        score = 0.0
        details = {}
        
        if not self.nadi_data:
            return LayerScore(
                layer_name="Nadi",
                score=0.0,
                max_score=10.0,
                details={'error': 'Nadi data not available'},
                interpretation="Nadi analysis not available"
            )
        
        try:
            # Check for auspicious amshas
            amsha_analysis = self.nadi_data.get('amsha_analysis', {})
            
            # Kalpavriksha amsha (+5 each)
            kalpavriksha_count = 0
            # Pushkara amsha (+3 each)
            pushkara_count = 0
            # Amrita amsha (+2 each)
            amrita_count = 0
            # Vairagya (renunciation) amsha (-5)
            vairagya_present = False
            
            # Placeholder: would analyze actual amshas
            # For now, assume neutral
            
            details = {
                'kalpavriksha_count': kalpavriksha_count,
                'pushkara_count': pushkara_count,
                'amrita_count': amrita_count,
                'vairagya_present': vairagya_present
            }
            
            interpretation = "Nadi analysis: "
            if score > 5:
                interpretation += "Strong auspicious amshas support marriage."
            elif score < -3:
                interpretation += "Renunciation themes may delay marriage."
            else:
                interpretation += "Neutral Nadi indicators."
            
        except Exception as e:
            logger.error(f"Error in Nadi layer: {e}")
            interpretation = f"Nadi analysis error: {e}"
        
        return LayerScore(
            layer_name="Nadi",
            score=max(-10.0, min(score, 10.0)),
            max_score=10.0,
            details=details,
            interpretation=interpretation
        )
    
    def _calculate_sahams_layer(self) -> LayerScore:
        """
        Layer 5: Sahams Analysis (-5 to +10 points).
        
        Analyzes Vivaha Saham and transit triggers.
        """
        score = 0.0
        details = {}
        
        # Placeholder implementation
        # Would analyze Vivaha Saham placement and transit hits
        
        interpretation = "Sahams analysis: Standard indicators."
        
        details = {
            'vivaha_saham_analyzed': False,
            'note': 'Full Sahams analysis requires Varshaphal integration'
        }
        
        return LayerScore(
            layer_name="Sahams",
            score=0.0,
            max_score=10.0,
            details=details,
            interpretation=interpretation
        )
    
    def _get_confidence_level(self, total: float) -> ConfidenceLevel:
        """Convert numeric score to confidence level."""
        if total >= 70:
            return ConfidenceLevel.VERY_HIGH
        elif total >= 50:
            return ConfidenceLevel.GOOD
        elif total >= 30:
            return ConfidenceLevel.MODERATE
        else:
            return ConfidenceLevel.CHALLENGING
    
    def _generate_badges(self, kp, d9, jaimini, nadi, sahams) -> List[str]:
        """Generate achievement badges based on scores."""
        badges = []
        
        if kp.score >= 30:
            badges.append("KP-Strong")
        elif kp.score >= 20:
            badges.append("KP-Good")
        
        if d9.score >= 20:
            badges.append("D9-Excellent")
        elif d9.score >= 15:
            badges.append("D9-Good")
        
        if jaimini.score >= 8:
            badges.append("Jaimini-Support")
        elif jaimini.score <= -8:
            badges.append("Jaimini-Challenge")
        
        if nadi.score >= 7:
            badges.append("Nadi-Blessing")
        elif nadi.score <= -5:
            badges.append("Nadi-Renunciation")
        
        return badges
    
    def _generate_verdict(self, total: float, level: ConfidenceLevel) -> str:
        """Generate overall verdict."""
        verdicts = {
            ConfidenceLevel.VERY_HIGH: "Very high marriage potential with strong timing windows",
            ConfidenceLevel.GOOD: "Good marriage potential, favorable periods expected",
            ConfidenceLevel.MODERATE: "Moderate marriage potential, timing is crucial",
            ConfidenceLevel.CHALLENGING: "Marriage possible but may face delays or challenges"
        }
        return verdicts[level]
    
    def _generate_interpretation(self, total, kp, d9, jaimini, nadi, sahams) -> str:
        """Generate comprehensive interpretation."""
        interp = f"Marriage confidence score: {total:.1f}/100. "
        interp += f"{self._generate_verdict(total, self._get_confidence_level(total))}. "
        
        # Add layer highlights
        if kp.score >= 30:
            interp += f"KP analysis is very strong ({kp.score:.0f}/40). "
        if d9.score >= 20:
            interp += f"D9 provides excellent support ({d9.score:.0f}/25). "
        if jaimini.score >= 6:
            interp += f"Jaimini indicators are favorable ({jaimini.score:+.0f}). "
        elif jaimini.score <= -6:
            interp += f"Jaimini shows challenges ({jaimini.score:+.0f}) requiring attention. "
        
        return interp
    
    def _analyze_factors(self, kp, d9, jaimini, nadi, sahams) -> tuple:
        """Extract strengths and challenges."""
        strengths = []
        challenges = []
        
        if kp.score >= 30:
            strengths.append(f"Strong KP support - {kp.interpretation}")
        elif kp.score < 15:
            challenges.append(f"Weak KP indicators - {kp.interpretation}")
        
        if d9.score >= 20:
            strengths.append(f"Excellent D9 support")
        elif d9.score < 10:
            challenges.append(f"D9 requires strengthening")
        
        if jaimini.score >= 6:
            strengths.append(f"Favorable Jaimini indicators")
        elif jaimini.score <= -6:
            challenges.append(f"Jaimini challenges present")
        
        return strengths, challenges
    
    def _generate_recommendations(self, total: float, challenges: List[str]) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if total < 40:
            recommendations.append("Consider compatibility analysis before marriage")
            recommendations.append("Consult with elders and astrologer for timing")
        
        if len(challenges) > 0:
            recommendations.append("Perform remedial measures for identified challenges")
            recommendations.append("Choose auspicious muhurta for marriage")
        
        if total >= 70:
            recommendations.append("Excellent prospects - proceed with confidence during favorable dashas")
        
        recommendations.append("Analyze timing windows using dasha and transit analysis")
        
        return recommendations


def calculate_marriage_confidence(chart_data: Dict) -> MarriageConfidenceResult:
    """
    Convenience function to calculate marriage confidence.
    
    Args:
        chart_data: Complete chart data dictionary
        
    Returns:
        MarriageConfidenceResult
    """
    scorer = MarriageConfidenceScorer(chart_data)
    return scorer.calculate_confidence()
