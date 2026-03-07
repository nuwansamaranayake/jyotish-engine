"""
Brigu System Utilities Models

Pydantic models for Brigu Nadi utilities including age calculations
and planet chain generation for AI storytelling.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Optional
from datetime import datetime


class AgeCalculation(BaseModel):
    """Precise age calculation for BCP (Brigu Chakra Paddhati) cycles"""
    birth_datetime: str = Field(description="Birth datetime (ISO format)")
    target_datetime: str = Field(description="Target datetime (ISO format)")
    
    # Precise breakdown
    years: int = Field(ge=0, description="Completed years")
    months: int = Field(ge=0, le=11, description="Completed months")
    days: int = Field(ge=0, le=31, description="Completed days")
    hours: int = Field(ge=0, le=23, description="Completed hours")
    
    # Totals
    total_days: int = Field(ge=0, description="Total days lived")
    decimal_years: float = Field(ge=0, description="Age in decimal years")
    
    # BCP (Brigu Chakra Paddhati) cycles
    current_cycle: int = Field(ge=0, description="Which 12-year cycle (0-based)")
    year_in_cycle: int = Field(ge=0, le=11, description="Year within current cycle (0-11)")
    cycle_planet: str = Field(description="Planet ruling current year in cycle")
    
    # Metadata
    age_string: str = Field(description="Human-readable age string")
    cycle_description: str = Field(description="BCP cycle interpretation")


class PlanetChainLink(BaseModel):
    """One link in planet relationship chain"""
    from_planet: str = Field(description="Source planet")
    to_planet: str = Field(description="Target planet")
    relationship: str = Field(
        description="Type: lord/occupant/aspect/conjunction/exchange"
    )
    relationship_details: Dict = Field(
        default_factory=dict,
        description="Additional details about the relationship"
    )
    narrative: str = Field(description="AI-friendly narrative for this link")


class PlanetChain(BaseModel):
    """Complete planet relationship chain"""
    chart_id: Optional[str] = None
    start_planet: str = Field(description="Starting planet of chain")
    chain_depth: int = Field(description="How many links in the chain")
    
    # The chain
    chain: List[PlanetChainLink] = Field(
        description="Sequential relationship links"
    )
    
    # Alternative chains
    alternative_chains: List[List[PlanetChainLink]] = Field(
        default_factory=list,
        description="Other possible relationship chains"
    )
    
    # Analysis
    chain_strength: str = Field(
        description="Overall chain strength: strong/moderate/weak"
    )
    narrative_summary: str = Field(
        description="Complete AI-friendly narrative of the chain"
    )
    
    # Interpretation
    key_themes: List[str] = Field(
        default_factory=list,
        description="Major themes revealed by the chain"
    )
    
    metadata: Dict = Field(default_factory=dict)


class AllPlanetChains(BaseModel):
    """All planet chains in the chart"""
    chart_id: Optional[str] = None
    planet_chains: Dict[str, PlanetChain] = Field(
        description="Chains starting from each planet"
    )
    
    # Key findings
    strongest_chain: Dict = Field(
        description="The most significant planet chain"
    )
    most_connected_planet: str = Field(
        description="Planet with most relationships"
    )
    
    # Narrative guidance
    storytelling_guidance: str = Field(
        description="How to use chains for AI predictions"
    )
    
    metadata: Dict = Field(default_factory=dict)


class AgeRequest(BaseModel):
    """Request for age calculation"""
    birth_datetime: datetime = Field(description="Birth datetime")
    target_datetime: datetime = Field(description="Target datetime")


class PlanetChainRequest(BaseModel):
    """Request for planet chain generation"""
    chart_id: Optional[str] = None
    start_planet: Optional[str] = Field(
        None,
        description="Starting planet (if None, analyze all)"
    )
    max_depth: int = Field(
        5,
        ge=1,
        le=10,
        description="Maximum chain depth (1-10)"
    )
    planets: Dict = Field(
        description="Planet positions and relationships"
    )
