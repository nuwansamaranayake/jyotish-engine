"""
Brigu System Utilities Service

Service for Brigu Nadi utilities including precise age calculations
and planet chain generation for AI storytelling.
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta

from src.models.brigu_utilities import (
    AgeCalculation, PlanetChainLink, PlanetChain, AllPlanetChains
)


class BriguUtilitiesService:
    """Service for Brigu system utilities"""
    
    # BCP (Brigu Chakra Paddhati) 12-year cycle planets
    BCP_CYCLE_PLANETS = [
        'Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 
        'Venus', 'Saturn', 'Rahu', 'Ketu', 'Mercury',
        'Venus', 'Saturn'  # 12 years total
    ]
    
    # Sign lordships
    SIGN_LORDS = {
        'Aries': 'Mars', 'Taurus': 'Venus', 'Gemini': 'Mercury',
        'Cancer': 'Moon', 'Leo': 'Sun', 'Virgo': 'Mercury',
        'Libra': 'Venus', 'Scorpio': 'Mars', 'Sagittarius': 'Jupiter',
        'Capricorn': 'Saturn', 'Aquarius': 'Saturn', 'Pisces': 'Jupiter'
    }
    
    SIGNS = [
        'Aries', 'Taurus', 'Gemini', 'Cancer', 'Leo', 'Virgo',
        'Libra', 'Scorpio', 'Sagittarius', 'Capricorn', 'Aquarius', 'Pisces'
    ]
    
    # Planet significations for narrative
    PLANET_THEMES = {
        'Sun': ['authority', 'vitality', 'father', 'government', 'leadership'],
        'Moon': ['mind', 'emotions', 'mother', 'public', 'nurturing'],
        'Mars': ['energy', 'courage', 'property', 'action', 'conflict'],
        'Mercury': ['intellect', 'communication', 'business', 'learning', 'analysis'],
        'Jupiter': ['wisdom', 'expansion', 'children', 'spirituality', 'growth'],
        'Venus': ['love', 'beauty', 'relationships', 'luxury', 'arts'],
        'Saturn': ['discipline', 'delays', 'karma', 'structure', 'longevity'],
        'Rahu': ['ambition', 'foreign', 'innovation', 'illusion', 'material desires'],
        'Ketu': ['spirituality', 'detachment', 'moksha', 'past life', 'liberation']
    }
    
    def calculate_age_from_date(
        self,
        birth_datetime: datetime,
        target_datetime: datetime
    ) -> AgeCalculation:
        """
        Calculate precise age for BCP (Brigu Chakra Paddhati) cycles.
        
        Args:
            birth_datetime: Birth date and time
            target_datetime: Target date and time
            
        Returns:
            Detailed age calculation with BCP cycle information
        """
        # Calculate time difference
        delta = target_datetime - birth_datetime
        
        # Total days
        total_days = delta.days
        
        # Precise breakdown
        years = target_datetime.year - birth_datetime.year
        months = target_datetime.month - birth_datetime.month
        days = target_datetime.day - birth_datetime.day
        hours = target_datetime.hour - birth_datetime.hour
        
        # Adjust for negative values
        if days < 0:
            months -= 1
            # Days in previous month
            prev_month = target_datetime.month - 1 if target_datetime.month > 1 else 12
            prev_year = target_datetime.year if target_datetime.month > 1 else target_datetime.year - 1
            days_in_prev_month = (datetime(prev_year, prev_month + 1, 1) - timedelta(days=1)).day if prev_month < 12 else 31
            days += days_in_prev_month
        
        if months < 0:
            years -= 1
            months += 12
        
        if hours < 0:
            days -= 1
            hours += 24
        
        # Decimal years
        decimal_years = total_days / 365.25
        
        # BCP cycle calculation (12-year cycles)
        current_cycle = years // 12
        year_in_cycle = years % 12
        cycle_planet = self.BCP_CYCLE_PLANETS[year_in_cycle]
        
        # Human-readable age
        age_parts = []
        if years > 0:
            age_parts.append(f"{years} year{'s' if years != 1 else ''}")
        if months > 0:
            age_parts.append(f"{months} month{'s' if months != 1 else ''}")
        if days > 0 or not age_parts:
            age_parts.append(f"{days} day{'s' if days != 1 else ''}")
        age_string = ", ".join(age_parts)
        
        # BCP cycle description
        cycle_description = (
            f"Currently in {current_cycle + 1}{'st' if current_cycle == 0 else 'nd' if current_cycle == 1 else 'rd' if current_cycle == 2 else 'th'} "
            f"12-year BCP cycle, year {year_in_cycle + 1} ruled by {cycle_planet}. "
            f"This year's themes relate to {', '.join(self.PLANET_THEMES.get(cycle_planet, ['planetary influence'])[:3])}."
        )
        
        return AgeCalculation(
            birth_datetime=birth_datetime.isoformat(),
            target_datetime=target_datetime.isoformat(),
            years=years,
            months=months,
            days=days,
            hours=hours,
            total_days=total_days,
            decimal_years=round(decimal_years, 2),
            current_cycle=current_cycle,
            year_in_cycle=year_in_cycle,
            cycle_planet=cycle_planet,
            age_string=age_string,
            cycle_description=cycle_description
        )
    
    def generate_planet_chain(
        self,
        start_planet: str,
        chart_data: Dict,
        max_depth: int = 5,
        chart_id: str = None
    ) -> PlanetChain:
        """
        Generate planet-to-planet relationship chain for AI storytelling.
        
        Args:
            start_planet: Starting planet name
            chart_data: Chart data with planet positions and relationships
            max_depth: Maximum chain depth
            chart_id: Optional chart identifier
            
        Returns:
            Complete planet chain with narrative
        """
        # Extract planet positions
        planet_positions = chart_data.get('planetary_positions', {})
        
        # Build relationship chain
        chain = []
        visited = set([start_planet])
        current_planet = start_planet
        
        for depth in range(max_depth):
            # Find next planet in chain
            next_link = self._find_next_link(
                current_planet, 
                planet_positions, 
                visited
            )
            
            if not next_link:
                break
            
            chain.append(next_link)
            visited.add(next_link.to_planet)
            current_planet = next_link.to_planet
        
        # Assess chain strength
        strength = self._assess_chain_strength(chain)
        
        # Generate narrative
        narrative = self._generate_chain_narrative(start_planet, chain)
        
        # Extract key themes
        themes = self._extract_key_themes(chain)
        
        return PlanetChain(
            chart_id=chart_id,
            start_planet=start_planet,
            chain_depth=len(chain),
            chain=chain,
            alternative_chains=[],  # Could be enhanced with multiple path search
            chain_strength=strength,
            narrative_summary=narrative,
            key_themes=themes,
            metadata={
                'calculated_at': datetime.utcnow().isoformat(),
                'methodology': 'Brigu Nadi Chain Analysis'
            }
        )
    
    def _find_next_link(
        self,
        current_planet: str,
        planet_positions: Dict,
        visited: set
    ) -> Optional[PlanetChainLink]:
        """Find next planet in relationship chain"""
        
        # Priority order: Lordship > Conjunction > Aspect
        
        # 1. Check if current planet rules a sign with another planet
        current_pos = planet_positions.get(current_planet, {})
        current_sign_num = int(current_pos.get('longitude', 0) / 30)
        current_sign = self.SIGNS[current_sign_num]
        
        # Find planets ruled by current planet
        for planet, data in planet_positions.items():
            if planet in visited or planet == current_planet:
                continue
            
            planet_sign_num = int(data.get('longitude', 0) / 30)
            planet_sign = self.SIGNS[planet_sign_num]
            
            # Check if current planet is lord of this planet's sign
            if self.SIGN_LORDS.get(planet_sign) == current_planet:
                narrative = (
                    f"{current_planet} rules {planet_sign}, where {planet} is placed. "
                    f"This creates a lord-occupant relationship, linking "
                    f"{', '.join(self.PLANET_THEMES.get(current_planet, [''])[:2])} with "
                    f"{', '.join(self.PLANET_THEMES.get(planet, [''])[:2])}."
                )
                
                return PlanetChainLink(
                    from_planet=current_planet,
                    to_planet=planet,
                    relationship='lord',
                    relationship_details={
                        'current_planet_rules': planet_sign,
                        'next_planet_in': planet_sign
                    },
                    narrative=narrative
                )
        
        # 2. Check for conjunction (planets in same sign)
        for planet, data in planet_positions.items():
            if planet in visited or planet == current_planet:
                continue
            
            planet_sign_num = int(data.get('longitude', 0) / 30)
            
            if planet_sign_num == current_sign_num:
                # Conjunction found
                current_degree = current_pos.get('longitude', 0) % 30
                planet_degree = data.get('longitude', 0) % 30
                separation = abs(current_degree - planet_degree)
                
                narrative = (
                    f"{current_planet} and {planet} are conjoined in {current_sign} "
                    f"(separation: {separation:.1f}°). Their energies blend, merging "
                    f"{', '.join(self.PLANET_THEMES.get(current_planet, [''])[:2])} with "
                    f"{', '.join(self.PLANET_THEMES.get(planet, [''])[:2])}."
                )
                
                return PlanetChainLink(
                    from_planet=current_planet,
                    to_planet=planet,
                    relationship='conjunction',
                    relationship_details={
                        'sign': current_sign,
                        'separation_degrees': round(separation, 2)
                    },
                    narrative=narrative
                )
        
        # 3. Check for aspect (simplified - 7th house aspect)
        aspect_sign_num = (current_sign_num + 6) % 12  # 7th from current
        aspect_sign = self.SIGNS[aspect_sign_num]
        
        for planet, data in planet_positions.items():
            if planet in visited or planet == current_planet:
                continue
            
            planet_sign_num = int(data.get('longitude', 0) / 30)
            
            if planet_sign_num == aspect_sign_num:
                narrative = (
                    f"{current_planet} aspects {planet} (7th house aspect from {current_sign} to {aspect_sign}). "
                    f"This creates influence from {', '.join(self.PLANET_THEMES.get(current_planet, [''])[:2])} "
                    f"toward {', '.join(self.PLANET_THEMES.get(planet, [''])[:2])}."
                )
                
                return PlanetChainLink(
                    from_planet=current_planet,
                    to_planet=planet,
                    relationship='aspect',
                    relationship_details={
                        'aspect_type': '7th_house',
                        'from_sign': current_sign,
                        'to_sign': aspect_sign
                    },
                    narrative=narrative
                )
        
        # No more links found
        return None
    
    def _assess_chain_strength(self, chain: List[PlanetChainLink]) -> str:
        """Assess overall chain strength"""
        if not chain:
            return "none"
        
        # Count relationship types
        lord_count = sum(1 for link in chain if link.relationship == 'lord')
        conjunction_count = sum(1 for link in chain if link.relationship == 'conjunction')
        
        # Strong chains have multiple lord relationships
        if lord_count >= 2 or (lord_count >= 1 and conjunction_count >= 1):
            return "strong"
        elif lord_count >= 1 or conjunction_count >= 2:
            return "moderate"
        else:
            return "weak"
    
    def _generate_chain_narrative(
        self,
        start_planet: str,
        chain: List[PlanetChainLink]
    ) -> str:
        """Generate AI-friendly narrative for entire chain"""
        if not chain:
            return f"{start_planet} has no significant relationship chain."
        
        # Build narrative
        planet_sequence = [start_planet] + [link.to_planet for link in chain]
        relationship_types = [link.relationship for link in chain]
        
        narrative = (
            f"Starting from {start_planet}, we trace a {len(chain)}-link chain: "
            f"{' → '.join(planet_sequence)}. "
        )
        
        # Add relationship summary
        narrative += "The connections are: "
        connection_descriptions = []
        for i, link in enumerate(chain):
            if link.relationship == 'lord':
                connection_descriptions.append(f"{link.from_planet} rules {link.to_planet}'s sign")
            elif link.relationship == 'conjunction':
                connection_descriptions.append(f"{link.from_planet} conjoins {link.to_planet}")
            elif link.relationship == 'aspect':
                connection_descriptions.append(f"{link.from_planet} aspects {link.to_planet}")
        
        narrative += "; ".join(connection_descriptions) + ". "
        
        # Add interpretive summary
        narrative += (
            f"This chain shows how {', '.join(self.PLANET_THEMES.get(start_planet, [''])[:2])} "
            f"ultimately influences {', '.join(self.PLANET_THEMES.get(chain[-1].to_planet, [''])[:2])}, "
            f"creating a narrative thread for predictive storytelling."
        )
        
        return narrative
    
    def _extract_key_themes(self, chain: List[PlanetChainLink]) -> List[str]:
        """Extract key themes from the chain"""
        if not chain:
            return []
        
        themes = []
        planets_involved = set([chain[0].from_planet] + [link.to_planet for link in chain])
        
        # Collect themes from all planets
        for planet in planets_involved:
            planet_themes = self.PLANET_THEMES.get(planet, [])
            themes.extend(planet_themes[:2])  # Take top 2 themes per planet
        
        # Remove duplicates and limit
        unique_themes = list(dict.fromkeys(themes))[:5]
        
        return unique_themes
    
    def generate_all_planet_chains(
        self,
        chart_data: Dict,
        max_depth: int = 5,
        chart_id: str = None
    ) -> AllPlanetChains:
        """
        Generate planet chains for all major planets.
        
        Args:
            chart_data: Complete chart data
            max_depth: Maximum chain depth
            chart_id: Optional chart identifier
            
        Returns:
            All planet chains with analysis
        """
        planet_positions = chart_data.get('planetary_positions', {})
        major_planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn']
        
        # Generate chain for each planet
        all_chains = {}
        for planet in major_planets:
            if planet in planet_positions:
                chain = self.generate_planet_chain(
                    start_planet=planet,
                    chart_data=chart_data,
                    max_depth=max_depth,
                    chart_id=chart_id
                )
                all_chains[planet] = chain
        
        # Find strongest chain
        strongest = max(
            all_chains.items(),
            key=lambda x: len(x[1].chain)
        )
        
        strongest_chain_info = {
            'planet': strongest[0],
            'depth': strongest[1].chain_depth,
            'strength': strongest[1].chain_strength,
            'narrative': strongest[1].narrative_summary
        }
        
        # Find most connected planet (appears most in chains)
        planet_counts = {}
        for chain_data in all_chains.values():
            for link in chain_data.chain:
                planet_counts[link.to_planet] = planet_counts.get(link.to_planet, 0) + 1
        
        most_connected = max(planet_counts.items(), key=lambda x: x[1])[0] if planet_counts else 'None'
        
        # Storytelling guidance
        guidance = (
            f"Use {strongest[0]} chain as primary narrative thread (depth: {strongest[1].chain_depth}). "
            f"{most_connected} is most connected and acts as a hub. "
            f"Chains reveal cause-effect relationships: use for predictive AI storytelling by "
            f"following planetary influences through their lords, conjunctions, and aspects."
        )
        
        return AllPlanetChains(
            chart_id=chart_id,
            planet_chains=all_chains,
            strongest_chain=strongest_chain_info,
            most_connected_planet=most_connected,
            storytelling_guidance=guidance,
            metadata={
                'calculated_at': datetime.utcnow().isoformat(),
                'methodology': 'Brigu Nadi Chain System',
                'chains_generated': len(all_chains)
            }
        )
