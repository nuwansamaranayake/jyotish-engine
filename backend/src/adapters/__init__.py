"""
Output Format Adapters for Comprehensive Chart

This module provides adapters to transform internal comprehensive chart data
into different output formats without changing the core calculation logic.

Pattern: Adapter/Strategy Pattern
Purpose: Decouple data generation from data representation
"""

from abc import ABC, abstractmethod
from typing import Dict, Any
from src.models.comprehensive_chart import ComprehensiveChart


class ChartOutputAdapter(ABC):
    """
    Abstract base class for chart output adapters.
    
    Each adapter transforms the internal ComprehensiveChart model
    into a specific output format (v1, v2.1, AI-optimized, etc.)
    """
    
    @abstractmethod
    def adapt(self, chart: ComprehensiveChart) -> Dict[str, Any]:
        """
        Transform internal chart data to target format.
        
        Args:
            chart: Internal ComprehensiveChart Pydantic model
            
        Returns:
            Dictionary in target format
        """
        pass
    
    @abstractmethod
    def get_format_version(self) -> str:
        """Return the format version identifier."""
        pass
    
    @abstractmethod
    def get_format_description(self) -> str:
        """Return human-readable description of this format."""
        pass
