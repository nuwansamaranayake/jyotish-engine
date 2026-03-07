"""
Vimshottari Dasha System Calculations

The Vimshottari Dasha is the most widely used dasha system in Vedic Astrology.
It divides a person's life into planetary periods based on the Moon's nakshatra at birth.

Key Features:
- 120-year cycle divided among 9 planets
- Mahadasha (major periods)
- Antardasha (sub-periods)
- Pratyantardasha (sub-sub-periods)
- Balance of dasha at birth calculated from Moon position in nakshatra
"""

from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import logging

logger = logging.getLogger(__name__)

# Vimshottari Dasha periods in years for each planet
VIMSHOTTARI_YEARS = {
    'Ketu': 7,
    'Venus': 20,
    'Sun': 6,
    'Moon': 10,
    'Mars': 7,
    'Rahu': 18,
    'Jupiter': 16,
    'Saturn': 19,
    'Mercury': 17,
}

# Dasha sequence starting from Ketu
DASHA_SEQUENCE = ['Ketu', 'Venus', 'Sun', 'Moon', 'Mars', 'Rahu', 'Jupiter', 'Saturn', 'Mercury']

# Nakshatra to starting dasha planet mapping
NAKSHATRA_DASHA_LORD = {
    1: 'Ketu',    # Ashwini
    2: 'Venus',   # Bharani
    3: 'Sun',     # Krittika
    4: 'Moon',    # Rohini
    5: 'Mars',    # Mrigashira
    6: 'Rahu',    # Ardra
    7: 'Jupiter', # Punarvasu
    8: 'Saturn',  # Pushya
    9: 'Mercury', # Ashlesha
    10: 'Ketu',   # Magha
    11: 'Venus',  # Purva Phalguni
    12: 'Sun',    # Uttara Phalguni
    13: 'Moon',   # Hasta
    14: 'Mars',   # Chitra
    15: 'Rahu',   # Swati
    16: 'Jupiter',# Vishakha
    17: 'Saturn', # Anuradha
    18: 'Mercury',# Jyeshtha
    19: 'Ketu',   # Mula
    20: 'Venus',  # Purva Ashadha
    21: 'Sun',    # Uttara Ashadha
    22: 'Moon',   # Shravana
    23: 'Mars',   # Dhanishta
    24: 'Rahu',   # Shatabhisha
    25: 'Jupiter',# Purva Bhadrapada
    26: 'Saturn', # Uttara Bhadrapada
    27: 'Mercury',# Revati
}


class VimshottariDasha:
    """
    Calculator for Vimshottari Dasha system.
    """
    
    def __init__(self, moon_longitude: float, birth_datetime: datetime):
        """
        Initialize Vimshottari Dasha calculator.
        
        Args:
            moon_longitude: Moon's sidereal longitude in degrees (0-360)
            birth_datetime: Birth date and time
        """
        self.moon_longitude = moon_longitude
        self.birth_datetime = birth_datetime
        
        # Calculate Moon's nakshatra
        nakshatra_span = 360 / 27  # 13.333... degrees
        self.moon_nakshatra = int(moon_longitude / nakshatra_span) + 1
        
        # Get starting dasha lord
        self.starting_dasha_lord = NAKSHATRA_DASHA_LORD[self.moon_nakshatra]
        
        # Calculate balance of starting dasha
        self.balance_years = self._calculate_balance_of_dasha()
        
        logger.info(f"Vimshottari Dasha initialized: Moon in nakshatra {self.moon_nakshatra}, "
                   f"Starting dasha: {self.starting_dasha_lord}, Balance: {self.balance_years:.2f} years")
    
    def _calculate_balance_of_dasha(self) -> float:
        """
        Calculate the balance (remaining portion) of the starting Mahadasha at birth.
        
        Returns:
            Balance in years
        """
        nakshatra_span = 360 / 27  # 13.333... degrees per nakshatra
        
        # Position within the nakshatra (0 to nakshatra_span)
        nakshatra_start = (self.moon_nakshatra - 1) * nakshatra_span
        position_in_nakshatra = self.moon_longitude - nakshatra_start
        
        # Fraction completed in the nakshatra (0 to 1)
        fraction_completed = position_in_nakshatra / nakshatra_span
        
        # Total years for the starting dasha
        total_years = VIMSHOTTARI_YEARS[self.starting_dasha_lord]
        
        # Balance = Total - (Fraction completed × Total)
        balance = total_years * (1 - fraction_completed)
        
        return balance
    
    def calculate_mahadashas(self, start_date: datetime = None, num_cycles: int = 1) -> List[Dict]:
        """
        Calculate Mahadasha periods.
        
        Args:
            start_date: Starting date (defaults to birth date)
            num_cycles: Number of 120-year cycles to calculate
            
        Returns:
            List of Mahadasha periods with start/end dates
        """
        if start_date is None:
            start_date = self.birth_datetime
        
        mahadashas = []
        current_date = start_date
        
        # Find the index of the starting dasha lord
        start_index = DASHA_SEQUENCE.index(self.starting_dasha_lord)
        
        # First Mahadasha (with balance)
        first_planet = DASHA_SEQUENCE[start_index]
        first_duration_years = self.balance_years
        first_end_date = current_date + timedelta(days=first_duration_years * 365.25)
        
        mahadashas.append({
            'planet': first_planet,
            'start_date': current_date.isoformat(),
            'end_date': first_end_date.isoformat(),
            'duration_years': first_duration_years,
            'is_balance': True
        })
        
        current_date = first_end_date
        
        # Calculate remaining dashas
        total_planets = len(DASHA_SEQUENCE)
        for cycle in range(num_cycles):
            for i in range(total_planets):
                # Skip the first one in first cycle (already calculated as balance)
                if cycle == 0 and i == 0:
                    continue
                
                planet_index = (start_index + i) % total_planets
                planet = DASHA_SEQUENCE[planet_index]
                duration_years = VIMSHOTTARI_YEARS[planet]
                end_date = current_date + timedelta(days=duration_years * 365.25)
                
                mahadashas.append({
                    'planet': planet,
                    'start_date': current_date.isoformat(),
                    'end_date': end_date.isoformat(),
                    'duration_years': duration_years,
                    'is_balance': False
                })
                
                current_date = end_date
        
        return mahadashas
    
    def calculate_antardashas(self, mahadasha_planet: str, mahadasha_start: datetime, 
                             mahadasha_duration_years: float) -> List[Dict]:
        """
        Calculate Antardasha (sub-periods) within a Mahadasha.
        
        Args:
            mahadasha_planet: The Mahadasha planet
            mahadasha_start: Start date of the Mahadasha
            mahadasha_duration_years: Duration of the Mahadasha in years
            
        Returns:
            List of Antardasha periods
        """
        antardashas = []
        
        # Find the starting index in dasha sequence
        maha_index = DASHA_SEQUENCE.index(mahadasha_planet)
        
        # Total days in this Mahadasha
        total_days = mahadasha_duration_years * 365.25
        
        current_date = mahadasha_start
        
        for i in range(len(DASHA_SEQUENCE)):
            antar_index = (maha_index + i) % len(DASHA_SEQUENCE)
            antar_planet = DASHA_SEQUENCE[antar_index]
            
            # Antardasha duration = (Mahadasha years × Antardasha years) / 120
            antar_years = (mahadasha_duration_years * VIMSHOTTARI_YEARS[antar_planet]) / 120
            antar_days = antar_years * 365.25
            
            end_date = current_date + timedelta(days=antar_days)
            
            antardashas.append({
                'planet': antar_planet,
                'start_date': current_date.isoformat(),
                'end_date': end_date.isoformat(),
                'duration_years': antar_years,
                'duration_days': int(antar_days)
            })
            
            current_date = end_date
        
        return antardashas
    
    def calculate_pratyantar_dashas(self, antardasha_planet: str, antardasha_start: datetime,
                                   antardasha_duration_years: float) -> List[Dict]:
        """
        Calculate Pratyantardasha (sub-sub-periods) within an Antardasha.
        
        Args:
            antardasha_planet: The Antardasha planet
            antardasha_start: Start date of the Antardasha
            antardasha_duration_years: Duration of the Antardasha in years
            
        Returns:
            List of Pratyantardasha periods
        """
        pratyantar_dashas = []
        
        # Find the starting index
        antar_index = DASHA_SEQUENCE.index(antardasha_planet)
        
        current_date = antardasha_start
        
        for i in range(len(DASHA_SEQUENCE)):
            pratyantar_index = (antar_index + i) % len(DASHA_SEQUENCE)
            pratyantar_planet = DASHA_SEQUENCE[pratyantar_index]
            
            # Pratyantardasha duration = (Antardasha years × Pratyantardasha years) / 120
            pratyantar_years = (antardasha_duration_years * VIMSHOTTARI_YEARS[pratyantar_planet]) / 120
            pratyantar_days = pratyantar_years * 365.25
            
            end_date = current_date + timedelta(days=pratyantar_days)
            
            pratyantar_dashas.append({
                'planet': pratyantar_planet,
                'start_date': current_date.isoformat(),
                'end_date': end_date.isoformat(),
                'duration_years': pratyantar_years,
                'duration_days': int(pratyantar_days)
            })
            
            current_date = end_date
        
        return pratyantar_dashas
    
    def calculate_sookshma_dashas(self, pratyantar_planet: str, pratyantar_start: datetime,
                                   pratyantar_duration_years: float) -> List[Dict]:
        """
        Calculate Sookshma (sub-sub-sub-periods) within a Pratyantardasha.
        
        Args:
            pratyantar_planet: The Pratyantardasha planet
            pratyantar_start: Start date of the Pratyantardasha
            pratyantar_duration_years: Duration of the Pratyantardasha in years
            
        Returns:
            List of Sookshma dasha periods
        """
        sookshma_dashas = []
        
        # Find the starting index
        pratyantar_index = DASHA_SEQUENCE.index(pratyantar_planet)
        
        current_date = pratyantar_start
        
        for i in range(len(DASHA_SEQUENCE)):
            sookshma_index = (pratyantar_index + i) % len(DASHA_SEQUENCE)
            sookshma_planet = DASHA_SEQUENCE[sookshma_index]
            
            # Sookshma duration = (Pratyantar years × Sookshma years) / 120
            sookshma_years = (pratyantar_duration_years * VIMSHOTTARI_YEARS[sookshma_planet]) / 120
            sookshma_days = sookshma_years * 365.25
            
            end_date = current_date + timedelta(days=sookshma_days)
            
            sookshma_dashas.append({
                'planet': sookshma_planet,
                'start_date': current_date.isoformat(),
                'end_date': end_date.isoformat(),
                'duration_years': sookshma_years,
                'duration_days': sookshma_days,
                'duration_hours': sookshma_days * 24
            })
            
            current_date = end_date
        
        return sookshma_dashas
    
    def calculate_prana_dashas(self, sookshma_planet: str, sookshma_start: datetime,
                               sookshma_duration_years: float) -> List[Dict]:
        """
        Calculate Prana (sub-sub-sub-sub-periods) within a Sookshma dasha.
        
        Args:
            sookshma_planet: The Sookshma dasha planet
            sookshma_start: Start date of the Sookshma dasha
            sookshma_duration_years: Duration of the Sookshma dasha in years
            
        Returns:
            List of Prana dasha periods
        """
        prana_dashas = []
        
        # Find the starting index
        sookshma_index = DASHA_SEQUENCE.index(sookshma_planet)
        
        current_date = sookshma_start
        
        for i in range(len(DASHA_SEQUENCE)):
            prana_index = (sookshma_index + i) % len(DASHA_SEQUENCE)
            prana_planet = DASHA_SEQUENCE[prana_index]
            
            # Prana duration = (Sookshma years × Prana years) / 120
            prana_years = (sookshma_duration_years * VIMSHOTTARI_YEARS[prana_planet]) / 120
            prana_days = prana_years * 365.25
            prana_hours = prana_days * 24
            prana_minutes = prana_hours * 60
            
            end_date = current_date + timedelta(days=prana_days)
            
            prana_dashas.append({
                'planet': prana_planet,
                'start_date': current_date.isoformat(),
                'end_date': end_date.isoformat(),
                'duration_years': prana_years,
                'duration_days': prana_days,
                'duration_hours': prana_hours,
                'duration_minutes': prana_minutes
            })
            
            current_date = end_date
        
        return prana_dashas
    
    def get_current_dasha(self, current_date: datetime = None) -> Dict:
        """
        Get the currently running Mahadasha, Antardasha, and Pratyantardasha.
        
        Args:
            current_date: Date to check (defaults to today)
            
        Returns:
            Dictionary with current dasha information at all levels
        """
        if current_date is None:
            current_date = datetime.now()
        
        # Calculate mahadashas for enough cycles
        mahadashas = self.calculate_mahadashas(num_cycles=2)
        
        # Find current Mahadasha
        current_maha = None
        for maha in mahadashas:
            maha_start = datetime.fromisoformat(maha['start_date'])
            maha_end = datetime.fromisoformat(maha['end_date'])
            if maha_start <= current_date < maha_end:
                current_maha = maha
                break
        
        if not current_maha:
            return {'error': 'Current date is outside calculated dasha range'}
        
        # Calculate Antardashas for current Mahadasha
        antardashas = self.calculate_antardashas(
            current_maha['planet'],
            datetime.fromisoformat(current_maha['start_date']),
            current_maha['duration_years']
        )
        
        # Find current Antardasha
        current_antar = None
        for antar in antardashas:
            antar_start = datetime.fromisoformat(antar['start_date'])
            antar_end = datetime.fromisoformat(antar['end_date'])
            if antar_start <= current_date < antar_end:
                current_antar = antar
                break
        
        # Calculate Pratyantar dashas for current Antardasha
        pratyantar_dashas = []
        current_pratyantar = None
        if current_antar:
            pratyantar_dashas = self.calculate_pratyantar_dashas(
                current_antar['planet'],
                datetime.fromisoformat(current_antar['start_date']),
                current_antar['duration_years']
            )
            
            # Find current Pratyantardasha
            for pratyantar in pratyantar_dashas:
                pratyantar_start = datetime.fromisoformat(pratyantar['start_date'])
                pratyantar_end = datetime.fromisoformat(pratyantar['end_date'])
                if pratyantar_start <= current_date < pratyantar_end:
                    current_pratyantar = pratyantar
                    break
        
        return {
            'mahadasha': current_maha,
            'antardasha': current_antar,
            'pratyantardasha': current_pratyantar,
            'as_of_date': current_date.isoformat()
        }
    
    def get_complete_dasha_tree(self, num_mahadashas: int = 3) -> List[Dict]:
        """
        Get complete dasha tree with all levels for specified number of Mahadashas.
        
        Args:
            num_mahadashas: Number of Mahadashas to include
            
        Returns:
            List of Mahadashas with nested Antardashas and Pratyantar dashas
        """
        mahadashas = self.calculate_mahadashas(num_cycles=1)[:num_mahadashas]
        
        complete_tree = []
        
        for maha in mahadashas:
            maha_start = datetime.fromisoformat(maha['start_date'])
            
            # Calculate all Antardashas
            antardashas = self.calculate_antardashas(
                maha['planet'],
                maha_start,
                maha['duration_years']
            )
            
            # For each Antardasha, calculate Pratyantar dashas
            for antar in antardashas:
                antar_start = datetime.fromisoformat(antar['start_date'])
                pratyantar_dashas = self.calculate_pratyantar_dashas(
                    antar['planet'],
                    antar_start,
                    antar['duration_years']
                )
                antar['pratyantar_dashas'] = pratyantar_dashas
            
            maha['antardashas'] = antardashas
            complete_tree.append(maha)
        
        return complete_tree


class YoginiDasha:
    """
    Calculator for Yogini Dasha system.
    
    Yogini Dasha is a 36-year cycle system based on Moon's nakshatra at birth.
    There are 8 Yoginis, each ruled by a planet and lasting different durations.
    """
    
    # Yogini names and their ruling planets
    YOGINI_DATA = [
        {'name': 'Mangala', 'planet': 'Moon', 'years': 1},
        {'name': 'Pingala', 'planet': 'Sun', 'years': 2},
        {'name': 'Dhanya', 'planet': 'Jupiter', 'years': 3},
        {'name': 'Bhramari', 'planet': 'Mars', 'years': 4},
        {'name': 'Bhadrika', 'planet': 'Mercury', 'years': 5},
        {'name': 'Ulka', 'planet': 'Saturn', 'years': 6},
        {'name': 'Siddha', 'planet': 'Venus', 'years': 7},
        {'name': 'Sankata', 'planet': 'Rahu', 'years': 8},
    ]
    
    # Nakshatra to Yogini mapping (1-27 nakshatras, 8 yoginis cycle)
    NAKSHATRA_TO_YOGINI = {
        1: 0,   # Ashwini -> Mangala
        2: 1,   # Bharani -> Pingala
        3: 2,   # Krittika -> Dhanya
        4: 3,   # Rohini -> Bhramari
        5: 4,   # Mrigashira -> Bhadrika
        6: 5,   # Ardra -> Ulka
        7: 6,   # Punarvasu -> Siddha
        8: 7,   # Pushya -> Sankata
        9: 0,   # Ashlesha -> Mangala (cycle repeats)
        10: 1,  # Magha -> Pingala
        11: 2,  # Purva Phalguni -> Dhanya
        12: 3,  # Uttara Phalguni -> Bhramari
        13: 4,  # Hasta -> Bhadrika
        14: 5,  # Chitra -> Ulka
        15: 6,  # Swati -> Siddha
        16: 7,  # Vishakha -> Sankata
        17: 0,  # Anuradha -> Mangala
        18: 1,  # Jyeshtha -> Pingala
        19: 2,  # Mula -> Dhanya
        20: 3,  # Purva Ashadha -> Bhramari
        21: 4,  # Uttara Ashadha -> Bhadrika
        22: 5,  # Shravana -> Ulka
        23: 6,  # Dhanishta -> Siddha
        24: 7,  # Shatabhisha -> Sankata
        25: 0,  # Purva Bhadrapada -> Mangala
        26: 1,  # Uttara Bhadrapada -> Pingala
        27: 2,  # Revati -> Dhanya
    }
    
    def __init__(self, moon_longitude: float, birth_datetime: datetime):
        """
        Initialize Yogini Dasha calculator.
        
        Args:
            moon_longitude: Moon's sidereal longitude in degrees (0-360)
            birth_datetime: Birth date and time
        """
        self.moon_longitude = moon_longitude
        self.birth_datetime = birth_datetime
        
        # Calculate Moon's nakshatra
        nakshatra_span = 360 / 27
        self.moon_nakshatra = int(moon_longitude / nakshatra_span) + 1
        
        # Get starting Yogini index
        self.starting_yogini_index = self.NAKSHATRA_TO_YOGINI[self.moon_nakshatra]
        self.starting_yogini = self.YOGINI_DATA[self.starting_yogini_index]
        
        # Calculate balance of starting Yogini dasha
        self.balance_years = self._calculate_balance()
        
        logger.info(f"Yogini Dasha initialized: Moon in nakshatra {self.moon_nakshatra}, "
                   f"Starting Yogini: {self.starting_yogini['name']} ({self.starting_yogini['planet']}), "
                   f"Balance: {self.balance_years:.2f} years")
    
    def _calculate_balance(self) -> float:
        """
        Calculate the balance (remaining portion) of the starting Yogini dasha at birth.
        
        Returns:
            Balance in years
        """
        nakshatra_span = 360 / 27
        
        # Position within the nakshatra
        nakshatra_start = (self.moon_nakshatra - 1) * nakshatra_span
        position_in_nakshatra = self.moon_longitude - nakshatra_start
        
        # Fraction completed
        fraction_completed = position_in_nakshatra / nakshatra_span
        
        # Total years for starting Yogini
        total_years = self.starting_yogini['years']
        
        # Balance = Total - Completed
        balance = total_years * (1 - fraction_completed)
        
        return balance
    
    def calculate_yogini_dashas(self, start_date: datetime = None, num_cycles: int = 3) -> List[Dict]:
        """
        Calculate Yogini dasha periods.
        
        Args:
            start_date: Starting date (defaults to birth date)
            num_cycles: Number of 36-year cycles to calculate
            
        Returns:
            List of Yogini dasha periods with start/end dates
        """
        if start_date is None:
            start_date = self.birth_datetime
        
        dashas = []
        current_date = start_date
        
        # First Yogini dasha (with balance)
        first_yogini = self.YOGINI_DATA[self.starting_yogini_index]
        first_duration_years = self.balance_years
        first_end_date = current_date + timedelta(days=first_duration_years * 365.25)
        
        dashas.append({
            'yogini': first_yogini['name'],
            'planet': first_yogini['planet'],
            'start_date': current_date.isoformat(),
            'end_date': first_end_date.isoformat(),
            'duration_years': first_duration_years,
            'is_balance': True
        })
        
        current_date = first_end_date
        
        # Calculate remaining dashas
        total_yoginis = len(self.YOGINI_DATA)
        for cycle in range(num_cycles):
            for i in range(total_yoginis):
                # Skip first one in first cycle (already calculated as balance)
                if cycle == 0 and i == 0:
                    continue
                
                yogini_index = (self.starting_yogini_index + i) % total_yoginis
                yogini = self.YOGINI_DATA[yogini_index]
                duration_years = yogini['years']
                end_date = current_date + timedelta(days=duration_years * 365.25)
                
                dashas.append({
                    'yogini': yogini['name'],
                    'planet': yogini['planet'],
                    'start_date': current_date.isoformat(),
                    'end_date': end_date.isoformat(),
                    'duration_years': duration_years,
                    'is_balance': False
                })
                
                current_date = end_date
        
        return dashas
    
    def calculate_sub_periods(self, main_yogini_name: str, main_start: datetime,
                             main_duration_years: float) -> List[Dict]:
        """
        Calculate sub-periods within a Yogini dasha.
        
        Args:
            main_yogini_name: Name of the main Yogini dasha
            main_start: Start date of the main Yogini dasha
            main_duration_years: Duration in years
            
        Returns:
            List of sub-period dashas
        """
        sub_periods = []
        
        # Find the main yogini index
        main_index = next(i for i, y in enumerate(self.YOGINI_DATA) if y['name'] == main_yogini_name)
        
        # Total days in main period
        total_days = main_duration_years * 365.25
        
        current_date = main_start
        
        for i in range(len(self.YOGINI_DATA)):
            sub_index = (main_index + i) % len(self.YOGINI_DATA)
            sub_yogini = self.YOGINI_DATA[sub_index]
            
            # Sub-period duration = (Main years × Sub years) / 36
            sub_years = (main_duration_years * sub_yogini['years']) / 36
            sub_days = sub_years * 365.25
            
            end_date = current_date + timedelta(days=sub_days)
            
            sub_periods.append({
                'yogini': sub_yogini['name'],
                'planet': sub_yogini['planet'],
                'start_date': current_date.isoformat(),
                'end_date': end_date.isoformat(),
                'duration_years': sub_years,
                'duration_days': int(sub_days)
            })
            
            current_date = end_date
        
        return sub_periods
    
    def get_current_yogini_dasha(self, current_date: datetime = None) -> Dict:
        """
        Get the currently running Yogini dasha.
        
        Args:
            current_date: Date to check (defaults to today)
            
        Returns:
            Dictionary with current Yogini dasha information
        """
        if current_date is None:
            current_date = datetime.now()
        
        # Calculate dashas for enough cycles
        dashas = self.calculate_yogini_dashas(num_cycles=3)
        
        # Find current dasha
        current_dasha = None
        for dasha in dashas:
            dasha_start = datetime.fromisoformat(dasha['start_date'])
            dasha_end = datetime.fromisoformat(dasha['end_date'])
            if dasha_start <= current_date < dasha_end:
                current_dasha = dasha
                break
        
        if not current_dasha:
            return {'error': 'Current date is outside calculated dasha range'}
        
        # Calculate sub-periods
        sub_periods = self.calculate_sub_periods(
            current_dasha['yogini'],
            datetime.fromisoformat(current_dasha['start_date']),
            current_dasha['duration_years']
        )
        
        # Find current sub-period
        current_sub = None
        for sub in sub_periods:
            sub_start = datetime.fromisoformat(sub['start_date'])
            sub_end = datetime.fromisoformat(sub['end_date'])
            if sub_start <= current_date < sub_end:
                current_sub = sub
                break
        
        return {
            'main_dasha': current_dasha,
            'sub_period': current_sub,
            'as_of_date': current_date.isoformat()
        }


class CharaDasha:
    """
    Calculator for Chara Dasha system (Jaimini).
    
    Chara Dasha is a sign-based dasha system from Jaimini astrology.
    It's based on the stronger of Ascendant or 7th house.
    Each sign rules for a number of years calculated from its strength.
    """
    
    # Sign names in order
    SIGNS = ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
             'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces']
    
    # Movable, Fixed, Dual classification
    SIGN_TYPES = {
        'Aries': 'Movable', 'Taurus': 'Fixed', 'Gemini': 'Dual',
        'Cancer': 'Movable', 'Leo': 'Fixed', 'Virgo': 'Dual',
        'Libra': 'Movable', 'Scorpio': 'Fixed', 'Sagittarius': 'Dual',
        'Capricorn': 'Movable', 'Aquarius': 'Fixed', 'Pisces': 'Dual'
    }
    
    def __init__(self, ascendant_longitude: float, planetary_positions: Dict, birth_datetime: datetime):
        """
        Initialize Chara Dasha calculator.
        
        Args:
            ascendant_longitude: Ascendant longitude in degrees
            planetary_positions: Dictionary of planetary positions
            birth_datetime: Birth date and time
        """
        self.ascendant_longitude = ascendant_longitude
        self.planetary_positions = planetary_positions
        self.birth_datetime = birth_datetime
        
        # Determine ascendant sign
        self.ascendant_sign_index = int(ascendant_longitude / 30)
        self.ascendant_sign = self.SIGNS[self.ascendant_sign_index]
        
        # Determine 7th house sign
        self.seventh_sign_index = (self.ascendant_sign_index + 6) % 12
        self.seventh_sign = self.SIGNS[self.seventh_sign_index]
        
        # Determine which is stronger (ascendant or 7th house)
        self.starting_sign = self._determine_starting_sign()
        self.starting_sign_index = self.SIGNS.index(self.starting_sign)
        
        # Determine direction (forward or reverse)
        self.is_reverse = self._is_reverse_direction()
        
        logger.info(f"Chara Dasha initialized: Starting sign: {self.starting_sign}, "
                   f"Direction: {'Reverse' if self.is_reverse else 'Forward'}")
    
    def _determine_starting_sign(self) -> str:
        """
        Determine whether to start from Ascendant or 7th house.
        
        Rule: If Ascendant is stronger (has more planets or lord is stronger),
        start from Ascendant. Otherwise, start from 7th house.
        
        Simplified rule: Check which has more planetary strength.
        """
        # Count planets in ascendant sign vs 7th sign
        asc_planets = 0
        seventh_planets = 0
        
        for planet_name, pos in self.planetary_positions.items():
            if planet_name == 'Ascendant':
                continue
            
            planet_sign_index = int(pos['longitude'] / 30)
            
            if planet_sign_index == self.ascendant_sign_index:
                asc_planets += 1
            elif planet_sign_index == self.seventh_sign_index:
                seventh_planets += 1
        
        # If equal or ascendant has more, start from ascendant
        if asc_planets >= seventh_planets:
            return self.ascendant_sign
        else:
            return self.seventh_sign
    
    def _is_reverse_direction(self) -> bool:
        """
        Determine if dasha runs in reverse order.
        
        Rule: For odd signs (Aries, Gemini, Leo, Libra, Sagittarius, Aquarius),
        direction is forward. For even signs, direction is reverse.
        """
        # Odd sign indices: 0, 2, 4, 6, 8, 10 (Aries=0, Gemini=2, etc.)
        return self.starting_sign_index % 2 == 1
    
    def _calculate_sign_years(self, sign_index: int) -> int:
        """
        Calculate the number of years a sign will rule.
        
        Traditional method: Count from sign to its lord's position.
        Simplified: Use fixed values based on sign type.
        
        Returns:
            Years of dasha (typically 1-12 years)
        """
        # Simplified calculation based on sign type
        # In practice, this requires counting houses to lord position
        # For now, using a standard distribution
        
        sign = self.SIGNS[sign_index]
        sign_type = self.SIGN_TYPES[sign]
        
        # Movable signs: shorter periods
        # Fixed signs: medium periods  
        # Dual signs: longer periods
        base_years = {
            'Movable': 7,
            'Fixed': 9,
            'Dual': 11
        }
        
        return base_years.get(sign_type, 9)
    
    def calculate_chara_dashas(self, num_cycles: int = 2) -> List[Dict]:
        """
        Calculate Chara Dasha periods.
        
        Args:
            num_cycles: Number of 12-sign cycles to calculate
            
        Returns:
            List of sign dasha periods with start/end dates
        """
        dashas = []
        current_date = self.birth_datetime
        
        for cycle in range(num_cycles):
            for i in range(12):
                # Calculate sign index based on direction
                if self.is_reverse:
                    sign_index = (self.starting_sign_index - i) % 12
                else:
                    sign_index = (self.starting_sign_index + i) % 12
                
                sign = self.SIGNS[sign_index]
                duration_years = self._calculate_sign_years(sign_index)
                end_date = current_date + timedelta(days=duration_years * 365.25)
                
                dashas.append({
                    'sign': sign,
                    'sign_number': sign_index + 1,
                    'start_date': current_date.isoformat(),
                    'end_date': end_date.isoformat(),
                    'duration_years': duration_years,
                    'cycle': cycle + 1
                })
                
                current_date = end_date
        
        return dashas
    
    def calculate_sub_dashas(self, main_sign: str, main_start: datetime,
                            main_duration_years: int) -> List[Dict]:
        """
        Calculate sub-dashas (Antara) within a main Chara dasha.
        
        Args:
            main_sign: The main sign dasha
            main_start: Start date of the main dasha
            main_duration_years: Duration in years
            
        Returns:
            List of sub-dasha periods
        """
        sub_dashas = []
        
        # Find the main sign index
        main_index = self.SIGNS.index(main_sign)
        
        # Determine sub-dasha direction (same as main)
        is_reverse = main_index % 2 == 1
        
        current_date = main_start
        total_days = main_duration_years * 365.25
        
        for i in range(12):
            # Calculate sign index based on direction
            if is_reverse:
                sub_index = (main_index - i) % 12
            else:
                sub_index = (main_index + i) % 12
            
            sub_sign = self.SIGNS[sub_index]
            
            # Each sub-dasha gets equal time within the main dasha
            sub_duration_days = total_days / 12
            end_date = current_date + timedelta(days=sub_duration_days)
            
            sub_dashas.append({
                'sign': sub_sign,
                'sign_number': sub_index + 1,
                'start_date': current_date.isoformat(),
                'end_date': end_date.isoformat(),
                'duration_months': main_duration_years,
                'duration_days': int(sub_duration_days)
            })
            
            current_date = end_date
        
        return sub_dashas
    
    def get_current_chara_dasha(self, current_date: datetime = None) -> Dict:
        """
        Get the currently running Chara dasha.
        
        Args:
            current_date: Date to check (defaults to today)
            
        Returns:
            Dictionary with current Chara dasha information
        """
        if current_date is None:
            current_date = datetime.now()
        
        # Calculate dashas for enough cycles
        dashas = self.calculate_chara_dashas(num_cycles=2)
        
        # Find current dasha
        current_dasha = None
        for dasha in dashas:
            dasha_start = datetime.fromisoformat(dasha['start_date'])
            dasha_end = datetime.fromisoformat(dasha['end_date'])
            if dasha_start <= current_date < dasha_end:
                current_dasha = dasha
                break
        
        if not current_dasha:
            return {'error': 'Current date is outside calculated dasha range'}
        
        # Calculate sub-dashas
        sub_dashas = self.calculate_sub_dashas(
            current_dasha['sign'],
            datetime.fromisoformat(current_dasha['start_date']),
            current_dasha['duration_years']
        )
        
        # Find current sub-dasha
        current_sub = None
        for sub in sub_dashas:
            sub_start = datetime.fromisoformat(sub['start_date'])
            sub_end = datetime.fromisoformat(sub['end_date'])
            if sub_start <= current_date < sub_end:
                current_sub = sub
                break
        
        return {
            'main_dasha': current_dasha,
            'sub_dasha': current_sub,
            'as_of_date': current_date.isoformat()
        }


# ═══════════════════════════════════════════════════════════════════
# Kaal Chakra Dasha (KCD) — Nakshatra-Navamsa based dasha system
# Reference: BPHS Chapter 46, Saravali, Jataka Parijata
# ═══════════════════════════════════════════════════════════════════

# Sign durations in KCD — based on planetary ruler, NOT sign modality
# Total per 9-sign half-cycle = 100 years
KCD_SIGN_YEARS = {
    'Aries': 7, 'Taurus': 16, 'Gemini': 9, 'Cancer': 21,
    'Leo': 5, 'Virgo': 9, 'Libra': 16, 'Scorpio': 7,
    'Sagittarius': 10, 'Capricorn': 4, 'Aquarius': 4, 'Pisces': 10,
}

# The 4 Kalachakra Chakra groups — each defines the 9-sign sequence per pada.
# Savya chakras progress forward; Apsavya chakras reverse.
# Source: BPHS Ch.46 / Saravali appendix tables

_ASWINI_CHAKRA = {  # Savya group 1
    1: ['Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius'],
    2: ['Capricorn', 'Aquarius', 'Pisces', 'Scorpio', 'Libra', 'Virgo', 'Cancer', 'Leo', 'Gemini'],
    3: ['Taurus', 'Aries', 'Pisces', 'Aquarius', 'Capricorn', 'Sagittarius', 'Aries', 'Taurus', 'Gemini'],
    4: ['Cancer', 'Leo', 'Virgo', 'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'],
}

_BHARANI_CHAKRA = {  # Savya group 2
    1: ['Scorpio', 'Libra', 'Virgo', 'Cancer', 'Leo', 'Gemini', 'Taurus', 'Aries', 'Pisces'],
    2: ['Aquarius', 'Capricorn', 'Sagittarius', 'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo'],
    3: ['Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces', 'Scorpio', 'Libra', 'Virgo'],
    4: ['Cancer', 'Leo', 'Gemini', 'Taurus', 'Aries', 'Pisces', 'Aquarius', 'Capricorn', 'Sagittarius'],
}

_ROHINI_CHAKRA = {  # Apsavya group 1
    1: ['Sagittarius', 'Capricorn', 'Aquarius', 'Pisces', 'Aries', 'Taurus', 'Gemini', 'Leo', 'Cancer'],
    2: ['Virgo', 'Libra', 'Scorpio', 'Pisces', 'Aquarius', 'Capricorn', 'Sagittarius', 'Scorpio', 'Libra'],
    3: ['Virgo', 'Leo', 'Cancer', 'Gemini', 'Taurus', 'Aries', 'Sagittarius', 'Capricorn', 'Aquarius'],
    4: ['Pisces', 'Aries', 'Taurus', 'Gemini', 'Leo', 'Cancer', 'Virgo', 'Libra', 'Scorpio'],
}

_MRIGASIRA_CHAKRA = {  # Apsavya group 2
    1: ['Pisces', 'Aquarius', 'Capricorn', 'Sagittarius', 'Scorpio', 'Libra', 'Virgo', 'Leo', 'Cancer'],
    2: ['Gemini', 'Taurus', 'Aries', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces', 'Aries', 'Taurus'],
    3: ['Gemini', 'Leo', 'Cancer', 'Virgo', 'Libra', 'Scorpio', 'Pisces', 'Aquarius', 'Capricorn'],
    4: ['Sagittarius', 'Scorpio', 'Libra', 'Virgo', 'Leo', 'Cancer', 'Gemini', 'Taurus', 'Aries'],
}

# Nakshatra → chakra group mapping (1-indexed nakshatra numbers)
# Aswini group nakshatras: Aswini(1), Krittika(3), Punarvasu(7), Aslesha(9),
#   Hasta(13), Swati(15), Mula(19), U.Ashadha(21), P.Bhadra(25), Revati(27)
# Bharani group: Bharani(2), Pushya(8), Chitra(14), P.Ashadha(20), U.Bhadra(26)
# Rohini group: Rohini(4), Ardra(6), Magha(10), U.Phalguni(12),
#   Vishakha(16), Jyeshtha(18), Shravana(22), Shatabhisha(24)
# Mrigasira group: Mrigasira(5), P.Phalguni(11), Anuradha(17), Dhanishtha(23)

_NAKSHATRA_TO_CHAKRA = {
    1: ('aswini', True),    # Ashwini → Savya
    2: ('bharani', True),   # Bharani → Savya
    3: ('aswini', True),    # Krittika → Savya
    4: ('rohini', False),   # Rohini → Apsavya
    5: ('mrigasira', False),# Mrigasira → Apsavya
    6: ('rohini', False),   # Ardra → Apsavya
    7: ('aswini', True),    # Punarvasu → Savya
    8: ('bharani', True),   # Pushya → Savya
    9: ('aswini', True),    # Ashlesha → Savya
    10: ('rohini', False),  # Magha → Apsavya
    11: ('mrigasira', False),# P.Phalguni → Apsavya
    12: ('rohini', False),  # U.Phalguni → Apsavya
    13: ('aswini', True),   # Hasta → Savya
    14: ('bharani', True),  # Chitra → Savya
    15: ('aswini', True),   # Swati → Savya
    16: ('rohini', False),  # Vishakha → Apsavya
    17: ('mrigasira', False),# Anuradha → Apsavya
    18: ('rohini', False),  # Jyeshtha → Apsavya
    19: ('aswini', True),   # Mula → Savya
    20: ('bharani', True),  # P.Ashadha → Savya
    21: ('aswini', True),   # U.Ashadha → Savya
    22: ('rohini', False),  # Shravana → Apsavya
    23: ('mrigasira', False),# Dhanishtha → Apsavya
    24: ('rohini', False),  # Shatabhisha → Apsavya
    25: ('aswini', True),   # P.Bhadrapada → Savya
    26: ('bharani', True),  # U.Bhadrapada → Savya
    27: ('aswini', True),   # Revati → Savya
}

_CHAKRA_TABLES = {
    'aswini': _ASWINI_CHAKRA,
    'bharani': _BHARANI_CHAKRA,
    'rohini': _ROHINI_CHAKRA,
    'mrigasira': _MRIGASIRA_CHAKRA,
}

SIGN_NUMBERS = {
    'Aries': 1, 'Taurus': 2, 'Gemini': 3, 'Cancer': 4,
    'Leo': 5, 'Virgo': 6, 'Libra': 7, 'Scorpio': 8,
    'Sagittarius': 9, 'Capricorn': 10, 'Aquarius': 11, 'Pisces': 12,
}


class KaalChakraDasha:
    """
    Calculator for Kaal Chakra Dasha (KCD) system.

    KCD is a nakshatra-navamsa-based dasha from BPHS Ch.46.
    Unlike Vimshottari (planet rulers), KCD assigns zodiac SIGNS to time periods.
    Each nakshatra pada maps to a specific 9-sign dasha sequence.
    Sign durations are fixed by planetary rulership (Mars=7, Venus=16, etc.).
    Total half-cycle = 100 years.
    """

    def __init__(self, moon_longitude: float, birth_datetime: datetime):
        self.moon_longitude = moon_longitude
        self.birth_datetime = birth_datetime

        # Derive nakshatra, pada, degree-in-nakshatra from Moon longitude
        nakshatra_span = 360.0 / 27.0  # 13.3333...°
        self.moon_nakshatra = int(moon_longitude / nakshatra_span) + 1  # 1-27
        nakshatra_start = (self.moon_nakshatra - 1) * nakshatra_span
        self.degree_in_nakshatra = moon_longitude - nakshatra_start  # 0 – 13.333
        pada_span = nakshatra_span / 4.0  # 3.3333...°
        self.moon_pada = min(int(self.degree_in_nakshatra / pada_span) + 1, 4)  # 1-4

        # Look up chakra group
        chakra_name, self.is_savya = _NAKSHATRA_TO_CHAKRA[self.moon_nakshatra]
        self.chakra_name = chakra_name
        self.sign_sequence = _CHAKRA_TABLES[chakra_name][self.moon_pada]  # 9 signs

        # Birth balance: fraction of first sign's dasha remaining
        degree_in_pada = self.degree_in_nakshatra % pada_span
        fraction_elapsed = degree_in_pada / pada_span
        first_sign = self.sign_sequence[0]
        self.balance_years = KCD_SIGN_YEARS[first_sign] * (1.0 - fraction_elapsed)

        # Deha / Jeeva
        if self.is_savya:
            self.deha_sign = self.sign_sequence[0]   # first sign
            self.jeeva_sign = self.sign_sequence[8]   # ninth (last) sign
        else:
            self.deha_sign = self.sign_sequence[8]    # last sign (reversed)
            self.jeeva_sign = self.sign_sequence[0]   # first sign (reversed)

        # Lion's Leap (Simhavalokan) — structural feature of KCD
        # The leap occurs at the midpoint of the 9-sign sequence (after the 5th sign)
        # Savya: leaps backward 5 signs; Apsavya: leaps forward 5 signs
        midpoint_sign = self.sign_sequence[4]  # 5th sign in sequence (0-indexed: 4)
        midpoint_sign_num = SIGN_NUMBERS[midpoint_sign]
        if self.is_savya:
            leap_target_num = ((midpoint_sign_num - 5 - 1) % 12) + 1
        else:
            leap_target_num = ((midpoint_sign_num + 5 - 1) % 12) + 1
        # Reverse lookup: number → sign name
        _NUM_TO_SIGN = {v: k for k, v in SIGN_NUMBERS.items()}
        self.lions_leap = {
            'active': True,  # Always structurally present in KCD
            'leap_from_sign': midpoint_sign,
            'leap_from_sign_number': midpoint_sign_num,
            'leap_to_sign': _NUM_TO_SIGN[leap_target_num],
            'leap_to_sign_number': leap_target_num,
            'position_in_sequence': 5,  # After 5th sign (0-indexed: 4)
        }

        logger.info(
            f"KCD initialized: nak={self.moon_nakshatra} pada={self.moon_pada} "
            f"chakra={chakra_name} {'Savya' if self.is_savya else 'Apsavya'} "
            f"start={first_sign} balance={self.balance_years:.2f}y "
            f"deha={self.deha_sign} jeeva={self.jeeva_sign} "
            f"leap={midpoint_sign}→{_NUM_TO_SIGN[leap_target_num]}"
        )

    # ------------------------------------------------------------------ #
    #  Timeline builder                                                    #
    # ------------------------------------------------------------------ #
    def calculate_kcd_dashas(self, num_cycles: int = 2) -> List[Dict]:
        """Build the full KCD timeline (main dasha level).

        Each cycle uses the 9-sign sequence.  The first sign uses birth
        balance; subsequent signs use their full duration.

        Phase B additions:
        - Lion's Leap: inserted after position 4 (5th sign) in each cycle
        - Reorientation: cycle 2 reverses the sign sequence direction
        - Each timeline entry tagged with 'is_lions_leap' and 'cycle_direction'

        Returns list of dicts with sign, sign_number, start_date, end_date,
        duration_years, is_deha, is_jeeva, cycle, is_lions_leap, cycle_direction.
        """
        timeline: List[Dict] = []
        current_date = self.birth_datetime

        for cycle in range(num_cycles):
            # Reorientation: cycle 2 reverses the sign sequence
            if cycle == 0:
                cycle_sequence = list(self.sign_sequence)
                cycle_direction = 'Savya' if self.is_savya else 'Apsavya'
            else:
                cycle_sequence = list(reversed(self.sign_sequence))
                cycle_direction = 'Apsavya' if self.is_savya else 'Savya'

            # Insert Lion's Leap sign after position 4 (5th sign)
            leap_sign = self.lions_leap['leap_to_sign']
            expanded_sequence = (
                cycle_sequence[:5]          # signs 0-4
                + [leap_sign]               # Lion's Leap insertion
                + cycle_sequence[5:]         # signs 5-8
            )

            for i, sign in enumerate(expanded_sequence):
                is_leap = (i == 5)  # Position 5 is the inserted leap sign
                if cycle == 0 and i == 0:
                    years = self.balance_years
                else:
                    years = KCD_SIGN_YEARS[sign]

                end_date = current_date + timedelta(days=years * 365.25)
                timeline.append({
                    'sign': sign,
                    'sign_number': SIGN_NUMBERS[sign],
                    'start_date': current_date.isoformat(),
                    'end_date': end_date.isoformat(),
                    'duration_years': round(years, 4),
                    'is_deha': sign == self.deha_sign,
                    'is_jeeva': sign == self.jeeva_sign,
                    'cycle': cycle + 1,
                    'is_lions_leap': is_leap,
                    'cycle_direction': cycle_direction,
                })
                current_date = end_date

        return timeline

    def calculate_sub_dashas(
        self, main_sign: str, main_start: datetime, main_duration_years: float
    ) -> List[Dict]:
        """Sub-dashas within a main KCD sign dasha.

        The sub-periods cycle through the SAME 9-sign sequence,
        proportionally dividing the main dasha's total days.
        """
        sub_dashas: List[Dict] = []
        total_days = main_duration_years * 365.25
        total_sub_years = sum(KCD_SIGN_YEARS[s] for s in self.sign_sequence)
        current_date = main_start

        for sign in self.sign_sequence:
            sub_years = KCD_SIGN_YEARS[sign]
            fraction = sub_years / total_sub_years
            sub_days = total_days * fraction
            end_date = current_date + timedelta(days=sub_days)
            sub_dashas.append({
                'sign': sign,
                'sign_number': SIGN_NUMBERS[sign],
                'start_date': current_date.isoformat(),
                'end_date': end_date.isoformat(),
                'duration_days': int(sub_days),
            })
            current_date = end_date

        return sub_dashas

    def get_current_kcd_dasha(self, current_date: datetime = None) -> Dict:
        """Find the currently running KCD main dasha + sub-dasha.

        Returns dict matching Chara dasha structure:
        {main_dasha: {...}, sub_dasha: {...}, as_of_date: ...}
        """
        if current_date is None:
            current_date = datetime.now()

        timeline = self.calculate_kcd_dashas(num_cycles=2)

        current_main = None
        for period in timeline:
            p_start = datetime.fromisoformat(period['start_date'])
            p_end = datetime.fromisoformat(period['end_date'])
            if p_start <= current_date < p_end:
                current_main = period
                break

        if not current_main:
            return {'main_dasha': None, 'sub_dasha': None,
                    'as_of_date': current_date.isoformat()}

        # Sub-dashas within current main
        sub_dashas = self.calculate_sub_dashas(
            current_main['sign'],
            datetime.fromisoformat(current_main['start_date']),
            current_main['duration_years'],
        )

        current_sub = None
        for sub in sub_dashas:
            s_start = datetime.fromisoformat(sub['start_date'])
            s_end = datetime.fromisoformat(sub['end_date'])
            if s_start <= current_date < s_end:
                current_sub = sub
                break

        # Determine if currently in Lion's Leap period
        in_lions_leap = current_main.get('is_lions_leap', False) if current_main else False
        # Determine reorientation (cycle 2 = reversed direction)
        current_cycle = current_main.get('cycle', 1) if current_main else 1
        reorientation_active = current_cycle >= 2

        return {
            'main_dasha': current_main,
            'sub_dasha': current_sub,
            'as_of_date': current_date.isoformat(),
            'in_lions_leap': in_lions_leap,
            'reorientation_active': reorientation_active,
            'current_cycle': current_cycle,
            'current_cycle_direction': current_main.get('cycle_direction', '') if current_main else '',
        }
