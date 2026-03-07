"""
Adapter Factory - Strategy Pattern Implementation

Factory to select and instantiate the appropriate output adapter
based on client preference or query parameter.

Usage:
    adapter = AdapterFactory.get_adapter("v2.1")
    formatted_data = adapter.adapt(chart_data)
"""

from typing import Dict, Type
from src.adapters import ChartOutputAdapter
from src.adapters.v1_adapter import V1Adapter
from src.adapters.v2_1_adapter import V21Adapter


class AdapterFactory:
    """
    Factory for creating chart output adapters.
    
    Implements Strategy Pattern for flexible output formatting.
    """
    
    # Registry of available adapters
    _adapters: Dict[str, Type[ChartOutputAdapter]] = {
        "1.0": V1Adapter,
        "v1": V1Adapter,
        "default": V1Adapter,
        
        "2.1": V21Adapter,
        "v2.1": V21Adapter,
        "v2": V21Adapter,
        "ai": V21Adapter,
        "ai-optimized": V21Adapter,
    }
    
    @classmethod
    def get_adapter(cls, format_version: str = "default") -> ChartOutputAdapter:
        """
        Get adapter instance for specified format.
        
        Args:
            format_version: Format identifier (e.g., "v1", "v2.1", "ai")
                          Defaults to "default" (v1)
        
        Returns:
            Instantiated adapter for the requested format
            
        Raises:
            ValueError: If format_version is not registered
        """
        adapter_class = cls._adapters.get(format_version.lower())
        
        if adapter_class is None:
            available = ", ".join(cls._adapters.keys())
            raise ValueError(
                f"Unknown format version '{format_version}'. "
                f"Available formats: {available}"
            )
        
        return adapter_class()
    
    @classmethod
    def register_adapter(
        cls, 
        format_identifier: str, 
        adapter_class: Type[ChartOutputAdapter]
    ) -> None:
        """
        Register a new adapter.
        
        Allows dynamic registration of custom adapters.
        
        Args:
            format_identifier: Identifier string (e.g., "v3", "custom")
            adapter_class: Adapter class implementing ChartOutputAdapter
        """
        cls._adapters[format_identifier.lower()] = adapter_class
    
    @classmethod
    def list_available_formats(cls) -> Dict[str, str]:
        """
        List all available format versions with descriptions.
        
        Returns:
            Dict mapping format identifiers to descriptions
        """
        formats = {}
        seen_classes = set()
        
        for identifier, adapter_class in cls._adapters.items():
            if adapter_class not in seen_classes:
                instance = adapter_class()
                formats[identifier] = f"{instance.get_format_version()}: {instance.get_format_description()}"
                seen_classes.add(adapter_class)
        
        return formats
