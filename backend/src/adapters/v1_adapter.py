"""
V1 Format Adapter - Current Default Format

This adapter provides the current output format with minimal transformation.
It's essentially a passthrough that uses Pydantic's model_dump() with some
field exclusions.
"""

from typing import Dict, Any
from src.adapters import ChartOutputAdapter
from src.models.comprehensive_chart import ComprehensiveChart


class V1Adapter(ChartOutputAdapter):
    """
    V1 format adapter - maintains backward compatibility.
    
    This is the current format used by all existing clients.
    """
    
    def adapt(self, chart: ComprehensiveChart) -> Dict[str, Any]:
        """
        Transform to V1 format (current format).
        
        This is essentially a direct Pydantic dump with field exclusions.
        """
        return chart.model_dump(
            mode='json',
            exclude_none=True,
            by_alias=True
        )
    
    def get_format_version(self) -> str:
        return "1.0"
    
    def get_format_description(self) -> str:
        return "Default format - backward compatible with all existing clients"
