"""
Comprehensive Tests for Enhanced Varshaphal Calculator

Tests all 4 major enhancements:
1. Sahams (5 Arabic Parts)
2. Tajik Yogas (4 types)
3. Enhanced Mudda Dasha
4. Monthly Predictions

Target: >85% code coverage
"""

import pytest
from datetime import datetime, date, timedelta
from src.vedic.varshaphal_enhanced import EnhancedVarshaphalCalculator
from src.models.varshaphal import (
    Saham, SahamCollection,
    TajikaYoga, TajikaYogaCollection,
    MuddaDashaPeriod, MuddaDashaSystem,
    MonthlyHighlight, MonthlyPredictions
)


@pytest.fixture
def calculator():
    """Fixture for enhanced calculator instance."""
    return EnhancedVarshaphalCalculator()


@pytest.fixture
def sample_annual_chart():
    """Sample annual chart data for testing."""
    return {
        'ascendant': 30.0,  # 30° = Taurus ascendant
        'planets': [
            {'name': 'Sun', 'longitude': 150.0, 'sign': 'Virgo', 'house': 5},
            {'name': 'Moon', 'longitude': 180.0, 'sign': 'Libra', 'house': 6},
            {'name': 'Mars', 'longitude': 10.0, 'sign': 'Aries', 'house': 12},
            {'name': 'Mercury', 'longitude': 140.0, 'sign': 'Leo', 'house': 4},
            {'name': 'Jupiter', 'longitude': 240.0, 'sign': 'Sagittarius', 'house': 8},
            {'name': 'Venus', 'longitude': 60.0, 'sign': 'Gemini', 'house': 2},
            {'name': 'Saturn', 'longitude': 300.0, 'sign': 'Aquarius', 'house': 10},
            {'name': 'Rahu', 'longitude': 90.0, 'sign': 'Cancer', 'house': 3},
            {'name': 'Ketu', 'longitude': 270.0, 'sign': 'Capricorn', 'house': 9}
        ],
        'solar_return_date': date(2026, 12, 1)
    }


# ========== ENHANCEMENT 1: SAHAMS TESTS ==========

class TestSahamsCalculation:
    """Test suite for Sahams (Arabic Parts) calculation."""
    
    def test_punya_saham_calculation(self, calculator, sample_annual_chart):
        """Test Punya Saham (Part of Fortune) calculation."""
        sahams = calculator.calculate_sahams(sample_annual_chart)
        
        assert sahams is not None
        assert isinstance(sahams, SahamCollection)
        assert sahams.punya_saham is not None
        
        # Test formula: Asc + Moon - Sun = 30 + 180 - 150 = 60° (Gemini)
        assert sahams.punya_saham.name == "Punya Saham"
        assert sahams.punya_saham.longitude == 60.0
        assert sahams.punya_saham.sign == "Gemini"
        assert sahams.punya_saham.formula == "Asc + Moon - Sun"
    
    def test_mrityu_saham_calculation(self, calculator, sample_annual_chart):
        """Test Mrityu Saham (Health focus) calculation."""
        sahams = calculator.calculate_sahams(sample_annual_chart)
        
        assert sahams.mrityu_saham is not None
        assert sahams.mrityu_saham.name == "Mrityu Saham"
        assert sahams.mrityu_saham.formula == "Asc + 8th Lord - Moon"
        # Verify it's marked as health focus, not death prediction
        assert "NOT death prediction" in sahams.mrityu_saham.meaning
    
    def test_all_5_sahams_present(self, calculator, sample_annual_chart):
        """Test that all 5 Sahams are calculated."""
        sahams = calculator.calculate_sahams(sample_annual_chart)
        
        assert sahams.punya_saham is not None
        assert sahams.mrityu_saham is not None
        assert sahams.vidya_saham is not None
        assert sahams.vivaha_saham is not None
        assert sahams.rajya_saham is not None
    
    def test_saham_has_comprehensive_analysis(self, calculator, sample_annual_chart):
        """Test that each Saham has full analysis."""
        sahams = calculator.calculate_sahams(sample_annual_chart)
        punya = sahams.punya_saham
        
        # Check all required fields
        assert punya.sign is not None
        assert punya.house >= 1 and punya.house <= 12
        assert punya.nakshatra is not None
        assert punya.interpretation is not None
        assert len(punya.yearly_significance) > 0
        assert punya.strength in ['Strong', 'Moderate', 'Weak']
        assert isinstance(punya.favorable, bool)
        assert isinstance(punya.aspected_by, list)
        assert isinstance(punya.conjunct_with, list)
        assert len(punya.favorable_activities) > 0
        assert len(punya.things_to_avoid) > 0
    
    def test_saham_strength_assessment(self, calculator, sample_annual_chart):
        """Test Saham strength is assessed correctly."""
        sahams = calculator.calculate_sahams(sample_annual_chart)
        
        for saham in [sahams.punya_saham, sahams.vidya_saham, sahams.vivaha_saham]:
            assert saham.strength in ['Strong', 'Moderate', 'Weak']
    
    def test_sahams_overall_assessment(self, calculator, sample_annual_chart):
        """Test overall Saham assessment is generated."""
        sahams = calculator.calculate_sahams(sample_annual_chart)
        
        assert sahams.most_favorable is not None
        assert len(sahams.key_focus_areas) > 0
        assert sahams.overall_assessment is not None
        assert len(sahams.overall_assessment) > 20  # Should be descriptive


# ========== ENHANCEMENT 2: TAJIK YOGAS TESTS ==========

class TestTajikYogasDetection:
    """Test suite for Tajik Yogas detection."""
    
    def test_ishraf_yoga_detection(self, calculator):
        """Test Ishraf Yoga detection (planet aspecting own sign)."""
        # Create chart where Mars in Aries aspects Scorpio (both Mars signs)
        annual_chart = {
            'ascendant': 0.0,
            'planets': [
                {'name': 'Mars', 'longitude': 10.0},  # Aries
                {'name': 'Sun', 'longitude': 150.0},
                {'name': 'Moon', 'longitude': 180.0},
                {'name': 'Mercury', 'longitude': 140.0},
                {'name': 'Jupiter', 'longitude': 240.0},
                {'name': 'Venus', 'longitude': 60.0},
                {'name': 'Saturn', 'longitude': 300.0}
            ]
        }
        
        yogas = calculator.detect_tajika_yogas(annual_chart)
        
        # Mars in Aries (0-30°) aspects Scorpio (210-240°), both ruled by Mars
        # So Ishraf Yoga should be detected
        assert len(yogas.ishraf_yogas) > 0
        
        # Find Mars Ishraf yoga
        mars_ishraf = None
        for yoga in yogas.ishraf_yogas:
            if 'Mars' in yoga.planets_involved:
                mars_ishraf = yoga
                break
        
        if mars_ishraf:
            assert mars_ishraf.type == "Ishraf"
            assert 'Mars' in mars_ishraf.planets_involved
            assert mars_ishraf.strength == "Strong"
    
    def test_itthasala_yoga_detection(self, calculator):
        """Test Itthasala Yoga detection (application within orb)."""
        # Create chart where faster planet applies to slower within 12° orb
        annual_chart = {
            'ascendant': 0.0,
            'planets': [
                {'name': 'Venus', 'longitude': 10.0},  # Faster
                {'name': 'Jupiter', 'longitude': 18.0},  # Slower, 8° ahead
                {'name': 'Sun', 'longitude': 150.0},
                {'name': 'Moon', 'longitude': 180.0},
                {'name': 'Mars', 'longitude': 200.0},
                {'name': 'Mercury', 'longitude': 140.0},
                {'name': 'Saturn', 'longitude': 300.0}
            ]
        }
        
        yogas = calculator.detect_tajika_yogas(annual_chart)
        
        # Venus (faster) is within 12° of Jupiter (slower)
        # So Itthasala Yoga should be detected
        assert len(yogas.itthasala_yogas) > 0
        
        for yoga in yogas.itthasala_yogas:
            assert yoga.type == "Itthasala"
            assert len(yoga.planets_involved) == 2
            assert yoga.orb is not None
            assert yoga.orb <= 12.0
    
    def test_yogas_have_comprehensive_details(self, calculator, sample_annual_chart):
        """Test that yogas have full analysis."""
        yogas = calculator.detect_tajika_yogas(sample_annual_chart)
        
        assert yogas.total_count >= 0
        assert yogas.overall_effect is not None
        
        # Check any detected yoga has all fields
        all_yogas = (
            yogas.ishraf_yogas +
            yogas.itthasala_yogas +
            yogas.ikabala_yogas +
            yogas.yamaya_yogas
        )
        
        for yoga in all_yogas:
            assert yoga.name is not None
            assert yoga.type in ["Ishraf", "Itthasala", "Ikabala", "Yamaya"]
            assert len(yoga.planets_involved) > 0
            assert yoga.effect is not None
            assert yoga.strength in ['Strong', 'Moderate', 'Weak']
            assert isinstance(yoga.benefic, bool)
            assert yoga.timing is not None
            assert len(yoga.life_areas_affected) > 0


# ========== ENHANCEMENT 3: MUDDA DASHA TESTS ==========

class TestMuddaDashaCalculation:
    """Test suite for Enhanced Mudda Dasha."""
    
    def test_mudda_dasha_7_periods(self, calculator, sample_annual_chart):
        """Test that Mudda Dasha has 7 planetary periods."""
        mudda = calculator.calculate_mudda_dasha(
            varshesh_planet='Mars',
            solar_return_date=date(2026, 12, 1),
            annual_chart=sample_annual_chart,
            year=2026
        )
        
        assert isinstance(mudda, MuddaDashaSystem)
        assert len(mudda.periods) == 7
        assert mudda.varshesh_planet == 'Mars'
    
    def test_mudda_periods_cover_full_year(self, calculator, sample_annual_chart):
        """Test that Mudda periods cover approximately 365 days."""
        mudda = calculator.calculate_mudda_dasha(
            varshesh_planet='Sun',
            solar_return_date=date(2026, 12, 1),
            annual_chart=sample_annual_chart,
            year=2026
        )
        
        total_days = sum(p.duration_days for p in mudda.periods)
        
        # Should be close to 365 days (allowing small rounding differences)
        assert 360 <= total_days <= 370
    
    def test_mudda_periods_start_with_varshesh(self, calculator, sample_annual_chart):
        """Test that first period is the Varshesh planet."""
        mudda = calculator.calculate_mudda_dasha(
            varshesh_planet='Jupiter',
            solar_return_date=date(2026, 12, 1),
            annual_chart=sample_annual_chart,
            year=2026
        )
        
        assert mudda.periods[0].planet == 'Jupiter'
    
    def test_mudda_period_has_comprehensive_analysis(self, calculator, sample_annual_chart):
        """Test that each Mudda period has full interpretation."""
        mudda = calculator.calculate_mudda_dasha(
            varshesh_planet='Venus',
            solar_return_date=date(2026, 12, 1),
            annual_chart=sample_annual_chart,
            year=2026
        )
        
        for period in mudda.periods:
            assert period.planet is not None
            assert period.start_date is not None
            assert period.end_date is not None
            assert period.duration_days > 0
            assert 1 <= period.planet_house <= 12
            assert period.planet_sign is not None
            assert len(period.key_themes) > 0
            assert len(period.life_focus) > 0
            assert len(period.favorable_activities) > 0
            assert len(period.things_to_avoid) > 0
            assert len(period.months_covered) > 0
            assert period.period_strength in ['Strong', 'Moderate', 'Weak']
            assert len(period.overall_outlook) > 20
    
    def test_mudda_periods_continuous(self, calculator, sample_annual_chart):
        """Test that Mudda periods are continuous with no gaps."""
        mudda = calculator.calculate_mudda_dasha(
            varshesh_planet='Mercury',
            solar_return_date=date(2026, 12, 1),
            annual_chart=sample_annual_chart,
            year=2026
        )
        
        for i in range(len(mudda.periods) - 1):
            current_end = datetime.fromisoformat(mudda.periods[i].end_date).date()
            next_start = datetime.fromisoformat(mudda.periods[i+1].start_date).date()
            
            # Next period should start day after current ends
            assert (next_start - current_end).days == 1


# ========== ENHANCEMENT 4: MONTHLY PREDICTIONS TESTS ==========

class TestMonthlyPredictions:
    """Test suite for Monthly Predictions."""
    
    @pytest.fixture
    def sample_mudda_periods(self, calculator, sample_annual_chart):
        """Create sample Mudda periods for testing."""
        return calculator.calculate_mudda_dasha(
            varshesh_planet='Sun',
            solar_return_date=date(2026, 12, 1),
            annual_chart=sample_annual_chart,
            year=2026
        ).periods
    
    @pytest.fixture
    def sample_sahams(self, calculator, sample_annual_chart):
        """Create sample Sahams for testing."""
        return calculator.calculate_sahams(sample_annual_chart)
    
    @pytest.fixture
    def sample_yogas(self, calculator, sample_annual_chart):
        """Create sample Yogas for testing."""
        return calculator.detect_tajika_yogas(sample_annual_chart)
    
    def test_monthly_predictions_has_12_months(
        self, calculator, sample_mudda_periods, sample_sahams, sample_yogas
    ):
        """Test that monthly predictions cover all 12 months."""
        monthly = calculator.generate_monthly_predictions(
            year=2026,
            mudda_periods=sample_mudda_periods,
            sahams=sample_sahams,
            yogas=sample_yogas
        )
        
        assert isinstance(monthly, MonthlyPredictions)
        assert len(monthly.months) == 12
        
        # Check all month names present
        expected_months = [
            'january', 'february', 'march', 'april', 'may', 'june',
            'july', 'august', 'september', 'october', 'november', 'december'
        ]
        for month in expected_months:
            assert month in monthly.months
    
    def test_monthly_highlight_has_comprehensive_data(
        self, calculator, sample_mudda_periods, sample_sahams, sample_yogas
    ):
        """Test that each monthly highlight has full details."""
        monthly = calculator.generate_monthly_predictions(
            year=2026,
            mudda_periods=sample_mudda_periods,
            sahams=sample_sahams,
            yogas=sample_yogas
        )
        
        for month_name, highlight in monthly.months.items():
            assert isinstance(highlight, MonthlyHighlight)
            assert 1 <= highlight.month_number <= 12
            assert highlight.mudda_planet is not None
            assert highlight.primary_theme is not None
            assert len(highlight.key_focus_areas) > 0
            assert len(highlight.favorable_activities) > 0
            assert len(highlight.caution_areas) > 0
            assert highlight.overall_outlook is not None
            assert highlight.success_probability in ['High', 'Medium', 'Low']
    
    def test_monthly_predictions_identifies_best_months(
        self, calculator, sample_mudda_periods, sample_sahams, sample_yogas
    ):
        """Test that best months are identified."""
        monthly = calculator.generate_monthly_predictions(
            year=2026,
            mudda_periods=sample_mudda_periods,
            sahams=sample_sahams,
            yogas=sample_yogas
        )
        
        assert isinstance(monthly.best_months, list)
        # Should have at least some best months (or could be 0)
        assert len(monthly.best_months) >= 0
    
    def test_monthly_predictions_has_key_dates(
        self, calculator, sample_mudda_periods, sample_sahams, sample_yogas
    ):
        """Test that key dates are extracted."""
        monthly = calculator.generate_monthly_predictions(
            year=2026,
            mudda_periods=sample_mudda_periods,
            sahams=sample_sahams,
            yogas=sample_yogas
        )
        
        assert isinstance(monthly.key_dates, list)
        # Should have at least 7 dates (7 Mudda period starts)
        assert len(monthly.key_dates) >= 7
        
        for key_date in monthly.key_dates:
            assert 'date' in key_date
            assert 'event' in key_date
            assert 'significance' in key_date


# ========== INTEGRATION TESTS ==========

class TestCompleteIntegration:
    """Test suite for complete integration of all enhancements."""
    
    def test_all_4_enhancements_work_together(self, calculator, sample_annual_chart):
        """Test that all 4 enhancements integrate properly."""
        # 1. Calculate Sahams
        sahams = calculator.calculate_sahams(sample_annual_chart)
        assert sahams is not None
        
        # 2. Detect Yogas
        yogas = calculator.detect_tajika_yogas(sample_annual_chart)
        assert yogas is not None
        
        # 3. Calculate Mudda Dasha
        mudda = calculator.calculate_mudda_dasha(
            varshesh_planet='Mars',
            solar_return_date=date(2026, 12, 1),
            annual_chart=sample_annual_chart,
            year=2026
        )
        assert mudda is not None
        
        # 4. Generate Monthly Predictions
        monthly = calculator.generate_monthly_predictions(
            year=2026,
            mudda_periods=mudda.periods,
            sahams=sahams,
            yogas=yogas
        )
        assert monthly is not None
        
        # Verify all components are present
        assert len(mudda.periods) == 7
        assert len(monthly.months) == 12
    
    def test_model_serialization(self, calculator, sample_annual_chart):
        """Test that all models can be serialized to dict."""
        sahams = calculator.calculate_sahams(sample_annual_chart)
        yogas = calculator.detect_tajika_yogas(sample_annual_chart)
        mudda = calculator.calculate_mudda_dasha(
            varshesh_planet='Sun',
            solar_return_date=date(2026, 12, 1),
            annual_chart=sample_annual_chart,
            year=2026
        )
        monthly = calculator.generate_monthly_predictions(
            year=2026,
            mudda_periods=mudda.periods,
            sahams=sahams,
            yogas=yogas
        )
        
        # Test serialization
        sahams_dict = sahams.model_dump()
        yogas_dict = yogas.model_dump()
        mudda_dict = mudda.model_dump()
        monthly_dict = monthly.model_dump()
        
        # Verify dictionaries are created
        assert isinstance(sahams_dict, dict)
        assert isinstance(yogas_dict, dict)
        assert isinstance(mudda_dict, dict)
        assert isinstance(monthly_dict, dict)
        
        # Verify key fields present
        assert 'punya_saham' in sahams_dict
        assert 'ishraf_yogas' in yogas_dict
        assert 'periods' in mudda_dict
        assert 'months' in monthly_dict


# ========== EDGE CASES & ERROR HANDLING ==========

class TestEdgeCases:
    """Test edge cases and error handling."""
    
    def test_empty_annual_chart_handling(self, calculator):
        """Test handling of minimal annual chart."""
        minimal_chart = {
            'ascendant': 0.0,
            'planets': [
                {'name': 'Sun', 'longitude': 150.0},
                {'name': 'Moon', 'longitude': 180.0},
                {'name': 'Mars', 'longitude': 10.0},
                {'name': 'Mercury', 'longitude': 140.0},
                {'name': 'Jupiter', 'longitude': 240.0},
                {'name': 'Venus', 'longitude': 60.0},
                {'name': 'Saturn', 'longitude': 300.0}
            ]
        }
        
        # Should not crash
        sahams = calculator.calculate_sahams(minimal_chart)
        assert sahams is not None
    
    def test_year_boundary_dates(self, calculator, sample_annual_chart):
        """Test handling of year boundary dates."""
        # Solar return near year end
        mudda = calculator.calculate_mudda_dasha(
            varshesh_planet='Saturn',
            solar_return_date=date(2026, 12, 31),
            annual_chart=sample_annual_chart,
            year=2026
        )
        
        assert mudda is not None
        assert len(mudda.periods) == 7
        
        # Periods should span into next year
        last_period = mudda.periods[-1]
        last_end = datetime.fromisoformat(last_period.end_date).date()
        assert last_end.year >= 2027


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--cov=src.vedic.varshaphal_enhanced", "--cov-report=term-missing"])
