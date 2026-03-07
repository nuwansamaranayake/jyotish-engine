# Chart Output Adapters

## Architecture Overview

This module implements the **Adapter/Strategy Pattern** to decouple data generation from data representation in the Jyotish Engine.

### Design Principle

```
Internal Calculation Engine (Pydantic Models)
            ↓
    Service Layer (Business Logic)
            ↓
    Adapter Layer (Format Transformation) ← **YOU ARE HERE**
            ↓
    Output Format (JSON v1, v2.1, AI-optimized, etc.)
```

**Key Benefits:**
- ✅ **Zero backend changes** needed for new output formats
- ✅ **Backward compatibility** maintained (v1 still works)
- ✅ **Easy to extend** - just add new adapter classes
- ✅ **Client choice** - clients can request their preferred format
- ✅ **Format evolution** without breaking existing integrations

---

## Available Formats

### V1 Format (Default)
- **Identifier:** `v1`, `1.0`, `default`
- **Purpose:** Current format, backward compatible
- **Use Case:** All existing clients
- **Status:** Production (default)

### V2.1 Format (AI-Optimized)
- **Identifier:** `v2.1`, `v2`, `ai`, `ai-optimized`
- **Purpose:** ChatGPT v2.1 spec - eliminates LLM confusion
- **Use Case:** AI/LLM consumption, Claude, GPT-4, etc.
- **Status:** Production-ready
- **Spec:** Based on ChatGPT's JSON v2.1 recommendation

**V2.1 Key Features:**
- Canonical `primary` block for natal identity
- Separates `points` (ASC, MC) from `bodies` (planets)
- Charts as array with `role` markers (natal_core, marriage_strength, etc.)
- Temporal scope warnings (e.g., Varshaphal is annual, not lifetime)
- Convenience `indices` for quick lookups

---

## Usage

### In API Endpoints

```python
from src.adapters.adapter_factory import AdapterFactory

# In your endpoint handler
@router.post("/generate")
async def generate_chart(
    birth_data: BirthData,
    format_version: str = Query("v1", description="Output format (v1, v2.1, ai)")
):
    # Generate internal chart data
    chart = await service.generate_comprehensive_chart(birth_data)
    
    # Select adapter based on client preference
    adapter = AdapterFactory.get_adapter(format_version)
    
    # Transform to requested format
    output = adapter.adapt(chart)
    
    return JSONResponse(content=output)
```

### Direct Usage

```python
from src.adapters.adapter_factory import AdapterFactory

# Get V1 adapter (default)
v1_adapter = AdapterFactory.get_adapter("v1")
v1_output = v1_adapter.adapt(chart_data)

# Get V2.1 adapter (AI-optimized)
v21_adapter = AdapterFactory.get_adapter("v2.1")
v21_output = v21_adapter.adapt(chart_data)

# List available formats
formats = AdapterFactory.list_available_formats()
print(formats)
```

---

## Creating Custom Adapters

### Step 1: Implement the Interface

```python
from src.adapters import ChartOutputAdapter
from src.models.comprehensive_chart import ComprehensiveChart
from typing import Dict, Any

class MyCustomAdapter(ChartOutputAdapter):
    
    def adapt(self, chart: ComprehensiveChart) -> Dict[str, Any]:
        """Transform to your custom format."""
        return {
            "custom_field": "custom_value",
            "data": chart.model_dump()
        }
    
    def get_format_version(self) -> str:
        return "custom-1.0"
    
    def get_format_description(self) -> str:
        return "My custom format for XYZ use case"
```

### Step 2: Register Your Adapter

```python
from src.adapters.adapter_factory import AdapterFactory

AdapterFactory.register_adapter("custom", MyCustomAdapter)

# Now use it
adapter = AdapterFactory.get_adapter("custom")
output = adapter.adapt(chart_data)
```

---

## V2.1 Format Specification

### Structure

```json
{
  "meta": {
    "schema_version": "2.1",
    "engine": "jyotish_engine",
    "generated_at": "2026-01-28T...",
    "sidereal": true,
    "ayanamsa": "Lahiri"
  },
  
  "primary": {
    "natal_chart_id": "D1",
    "natal_point_refs": {
      "asc": {"chart_id": "D1", "point_id": "ASC"}
    },
    "natal_signatures": {
      "asc_sign": "Pisces",
      "moon_sign": "Libra",
      "sun_sign": "Pisces"
    },
    "_usage_note": "USE THIS for natal identity questions"
  },
  
  "charts": [
    {
      "chart_id": "D1",
      "name": "Rashi",
      "role": "natal_core",
      "priority": 1,
      "use_for": ["personality", "health", "general_life"],
      "points": {
        "ASC": {
          "point_id": "ASC",
          "longitude": 335.81,
          "sign_name": "Pisces",
          ...
        }
      },
      "bodies": {
        "SUN": {
          "body_id": "SUN",
          "longitude": 341.42,
          "is_retrograde": false,
          ...
        },
        "MOON": {...}
      }
    },
    {
      "chart_id": "D9",
      "role": "marriage_strength",
      "_warning": "DO NOT use D9 Ascendant for natal personality"
      ...
    }
  ],
  
  "timing": {
    "vimshottari": {...},
    "varshaphal": {
      "_temporal_scope": "annual",
      "_warning": "Solar return year only"
    }
  },
  
  "indices": {
    "planet_houses": {"Sun": 1, "Moon": 8},
    "house_occupants": {1: ["Sun", "Mercury"], 8: ["Moon"]}
  },
  
  "legacy": {
    "raw_engine_output": {...},
    "format_version": "1.0"
  }
}
```

### Key Differences from V1

| Aspect | V1 | V2.1 |
|--------|----|----|
| **Ascendant** | Mixed with planets | Separated as `points.ASC` |
| **Charts structure** | Dict with keys like `d1_rashi` | Array with role markers |
| **Natal identity** | Implicit (search D1) | Explicit `primary` block |
| **Temporal scope** | Implicit | Explicit warnings |
| **Convenience lookups** | None | `indices` for quick access |
| **Migration support** | N/A | `legacy` block preserved |

---

## Testing

### Unit Tests

```python
def test_v1_adapter():
    chart = create_test_chart()
    adapter = AdapterFactory.get_adapter("v1")
    output = adapter.adapt(chart)
    
    assert "charts" in output
    assert "d1_rashi" in output["charts"]

def test_v21_adapter():
    chart = create_test_chart()
    adapter = AdapterFactory.get_adapter("v2.1")
    output = adapter.adapt(chart)
    
    assert "meta" in output
    assert output["meta"]["schema_version"] == "2.1"
    assert "primary" in output
    assert output["primary"]["natal_chart_id"] == "D1"
    assert isinstance(output["charts"], list)
```

---

## Migration Guide

### For Backend Developers

**No changes needed!** The adapter layer handles everything.

### For API Consumers

1. **Existing V1 clients:** Nothing changes. Keep using default format.
2. **New AI/LLM clients:** Add `?format=v2.1` query parameter
3. **Custom needs:** Create your own adapter (see above)

### Example API Calls

```bash
# V1 format (default)
curl -X POST /api/v2/comprehensive/generate \
  -d '{"name":"Test","birth_datetime":"2005-01-25T20:58:00",...}'

# V2.1 format (AI-optimized)
curl -X POST /api/v2/comprehensive/generate?format=v2.1 \
  -d '{"name":"Test","birth_datetime":"2005-01-25T20:58:00",...}'
```

---

## Performance Considerations

- **V1 Adapter:** Near-zero overhead (direct Pydantic dump)
- **V2.1 Adapter:** ~2-5ms overhead for transformation
- **Memory:** Minimal (single pass transformation)
- **Caching:** Consider caching adapted output for repeated requests

---

## Future Formats

Potential future adapters:

- **V3 Streaming:** JSON streaming for large charts
- **GraphQL:** GraphQL schema adapter
- **Binary:** Protocol Buffers for mobile apps
- **Legacy:** Older Jagannatha Hora format
- **JYOTISH ML:** Machine learning training format

---

## Contributing

To add a new format:

1. Create `src/adapters/your_format_adapter.py`
2. Implement `ChartOutputAdapter` interface
3. Register in `adapter_factory.py`
4. Add tests in `tests/adapters/`
5. Update this README

---

## References

- ChatGPT JSON v2.1 Spec: [Warp Notebook B6YYCVFH8T3COn8s8qJMoo]
- Adapter Pattern: Gang of Four Design Patterns
- Strategy Pattern: Head First Design Patterns

---

**Last Updated:** 2026-01-28  
**Maintainer:** Jyotish Engine Contributors
