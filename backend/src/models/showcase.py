from pydantic import BaseModel, Field
from typing import Optional

class BirthDataRequest(BaseModel):
    """Standard birth data model"""
    name: str = Field(..., min_length=1, max_length=100)
    birth_datetime: str = Field(..., description="ISO 8601 format")
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    timezone: str
    location_name: str

class ShowcaseRequest(BaseModel):
    """
    Free tier showcase request.
    
    Returns comprehensive profile with:
    - D1 Chart
    - Current Vimshottari Dasha
    - Birth Panchang
    - Current Transits
    """
    
    birth_data: BirthDataRequest
    
    # Optional: Email for lead generation
    email: Optional[str] = Field(None, description="For upgrade notifications")
