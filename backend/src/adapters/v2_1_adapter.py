"""
V2.1 Format Adapter - AI-Optimized Structure

Implements ChatGPT's recommended JSON schema v2.1:
- Separates points (ASC, MC) from bodies (planets)
- Adds canonical 'primary' block for natal identity
- Adds role/priority markers to charts
- Eliminates Ascendant duplication confusion
- Optimized for LLM consumption

Reference: ChatGPT JSON v2.1 specification
"""

from typing import Dict, Any, List
from src.adapters import ChartOutputAdapter
from src.models.comprehensive_chart import ComprehensiveChart


class V21Adapter(ChartOutputAdapter):
    """
    V2.1 format adapter - AI-optimized structure.
    
    This adapter transforms the internal model to ChatGPT's
    recommended v2.1 specification with clear disambiguation.
    """
    
    def adapt(self, chart: ComprehensiveChart) -> Dict[str, Any]:
        """
        Transform to V2.1 AI-optimized format with full validation.
        
        Key features:
        1. Meta block with schema version
        2. Primary block for canonical natal identity (MANDATORY)
        3. Charts array with role markers and authority
        4. Validation block with semantic checks
        5. LLM contract for consumption rules
        6. Indices for easy lookup
        7. Legacy block with deprecated fields quarantined
        
        Raises ValueError if validation fails.
        """
        
        # 1. Build meta block
        meta = {
            "schema_version": "2.1",
            "engine": "jyotish_engine",
            "engine_version": chart.metadata.software.split('/')[-1] if hasattr(chart.metadata, 'software') else "1.0.0",
            "generated_at": chart.metadata.calculated_on,
            "sidereal": True,
            "ayanamsa": chart.metadata.ayanamsha
        }
        
        # 2. Build primary block (canonical source of truth)
        primary = self._build_primary_block(chart)
        
        # 3. Transform charts to array format with roles and authority
        charts_array = self._transform_charts_to_array(chart, primary)
        
        # 4. Build timing section
        timing = self._build_timing_section(chart)
        
        # 5. Build indices (chart lookup map + existing indices)
        indices = self._build_indices(chart, charts_array)
        
        # 6. Build validation block
        validation = self._build_validation_block(primary, charts_array)
        
        # 7. Build LLM contract (static system instructions)
        llm_contract = self._build_llm_contract()
        
        # 8. Legacy block with quarantined duplicates
        legacy = self._build_legacy_block(chart)
        
        # Final structure
        result = {
            "meta": meta,
            "primary": primary,
            "charts": charts_array,
            "timing": timing,
            "indices": indices,
            "validation": validation,
            "llm_contract": llm_contract,
            "legacy": legacy
        }
        
        # Fail fast if validation failed
        if validation["status"] != "pass":
            failed_checks = [c["id"] for c in validation["checks"] if not c["ok"]]
            raise ValueError(f"Validation failed: {', '.join(failed_checks)}")
        
        return result
    
    def _build_primary_block(self, chart: ComprehensiveChart) -> Dict[str, Any]:
        """
        Build canonical primary block with mandatory D1 Ascendant anchor.
        
        This is the single source of truth for natal identity.
        Must contain:
        - canonical_for_core: {chart_id: "d1_lagna", type: "D1"}
        - anchors.d1_lagna.ascendant with exact fields
        - ai_rules with conflict policy
        
        Raises ValueError if D1 Ascendant data is missing.
        """
        # Extract D1 data
        d1_chart = chart.charts.d1_lagna
        if not d1_chart:
            raise ValueError("Missing D1 chart data for primary block")
        
        # Get ascendant info from Chart model fields
        longitude = d1_chart.ascendant
        sign_name = d1_chart.ascendant_sign
        
        if not longitude or not sign_name:
            raise ValueError("Missing ascendant or ascendant_sign in D1 chart")
        
        # Calculate longitude within sign (0-30)
        sign_index = self._get_sign_index(sign_name)
        longitude_in_sign = longitude - ((sign_index - 1) * 30)
        
        # Try to find Ascendant in planets list for nakshatra data
        nakshatra_name = None
        nakshatra_pada = None
        
        for planet in d1_chart.planets:
            if planet.name == 'Ascendant' or planet.planet == 'Ascendant':
                nakshatra_name = planet.nakshatra.name if hasattr(planet.nakshatra, 'name') else str(planet.nakshatra)
                nakshatra_pada = planet.nakshatra.pada if hasattr(planet.nakshatra, 'pada') else None
                break
        
        # If nakshatra not found in planets, calculate from longitude
        if not nakshatra_name:
            nakshatra_number = int((longitude * 27) / 360) + 1
            nakshatra_pada = int(((longitude * 27) % 360) / 3.333333) % 4 + 1
            nakshatra_names = [
                "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
                "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
                "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
                "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
                "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
                "Uttara Bhadrapada", "Revati"
            ]
            nakshatra_name = nakshatra_names[nakshatra_number - 1] if 1 <= nakshatra_number <= 27 else "Unknown"
        
        # Build canonical primary block with exact structure
        return {
            "canonical_for_core": {
                "chart_id": "D1",  # Fixed: Match actual D1 chart_id
                "type": "D1"
            },
            "anchors": {
                "d1_lagna": {
                    "ascendant": {
                        "sign": sign_name,
                        "sign_index": self._get_sign_index(sign_name),
                        "longitude": longitude,
                        "longitude_in_sign": longitude_in_sign,
                        "nakshatra": {
                            "name": nakshatra_name,
                            "pada": nakshatra_pada
                        }
                    }
                }
            },
            "ai_rules": {
                "core_lagna_source_path": "primary.anchors.d1_lagna.ascendant",
                "allowed_core_chart_types": ["D1"],
                "conflict_policy": "reject_file"
            }
        }
    
    def _transform_charts_to_array(self, chart: ComprehensiveChart, primary: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Transform charts from dict to array format with role markers, authority, and ascendant_data.
        
        Each chart gets:
        - chart_id, role, priority, use_for
        - authority: {scope, level} markers
        - ascendant_data: structured ascendant info
        - canonical_for_core: true (D1 only)
        - bodies: planets (excluding Ascendant from planets list)
        """
        charts_array = []
        
        # D1 - Natal Core (special handling)
        if chart.charts.d1_lagna:
            d1_transformed = self._transform_single_chart(
                chart.charts.d1_lagna,
                chart_id="D1",
                name="Rashi",
                role="natal_core",
                priority=1,
                use_for=["personality", "health", "general_life"],
                is_d1=True
            )
            # Add canonical flag and authority to D1
            d1_transformed["canonical_for_core"] = True
            d1_transformed["authority"] = {
                "scope": "natal_identity",
                "level": "absolute"
            }
            # Note: ascendant_data removed - now in points.ASC (v2.1 fix)
            charts_array.append(d1_transformed)
        
        # D9 - Navamsa
        if hasattr(chart.charts, 'd9_navamsa') and chart.charts.d9_navamsa:
            charts_array.append(self._transform_single_chart(
                chart.charts.d9_navamsa,
                chart_id="D9",
                name="Navamsa",
                role="marriage_strength",
                priority=2,
                use_for=["marriage", "spouse", "dharma"],
                is_d1=False
            ))
        
        # D10 - Dasamsa
        if hasattr(chart.charts, 'd10_dasamsa') and chart.charts.d10_dasamsa:
            charts_array.append(self._transform_single_chart(
                chart.charts.d10_dasamsa,
                chart_id="D10",
                name="Dasamsa",
                role="career_detail",
                priority=3,
                use_for=["career", "profession", "status"],
                is_d1=False
            ))
        
        # Add other divisional charts...
        # D3, D7, D12, D60, etc.
        
        return charts_array
    
    def _transform_single_chart(
        self, 
        chart_data: Any,
        chart_id: str,
        name: str,
        role: str,
        priority: int,
        use_for: List[str],
        is_d1: bool = False
    ) -> Dict[str, Any]:
        """
        Transform a single chart to v2.1 format.
        
        Fix: Add points.ASC for D1, keep ascendant out of bodies.
        """
        # Only include bodies (planets), NOT Ascendant
        bodies = {}
        asc_planet = None
        
        for planet in chart_data.planets:
            # Capture Ascendant for points section (D1 only)
            if planet.name == 'Ascendant':
                asc_planet = planet
                continue
                
            bodies[planet.name.upper()] = {
                "body_id": planet.name.upper(),
                "longitude": planet.longitude,
                "sign_index": self._get_sign_index(planet.sign_name),
                "sign_name": planet.sign_name,
                "longitude_in_sign": planet.longitude_in_rashi,
                "house": planet.house,
                "is_retrograde": planet.is_retrograde,
                "dignity": planet.dignity,
                "nakshatra": {
                    "name": planet.nakshatra.name if hasattr(planet.nakshatra, 'name') else str(planet.nakshatra),
                    "pada": planet.nakshatra.pada if hasattr(planet.nakshatra, 'pada') else planet.pada
                }
            }
        
        result = {
            "chart_id": chart_id,
            "type": chart_id,
            "name": name,
            "role": role,
            "priority": priority,
            "use_for": use_for,
            "system": {
                "houses": "whole_sign",
                "zodiac": "sidereal"
            }
        }
        
        # Add points.ASC for D1 chart (Fix from v2.1 spec)
        if is_d1:
            longitude = chart_data.ascendant
            sign_name = chart_data.ascendant_sign
            sign_index = self._get_sign_index(sign_name)
            longitude_in_sign = longitude - ((sign_index - 1) * 30)
            
            # Try to get nakshatra from Ascendant planet if it exists
            nakshatra_name = None
            nakshatra_pada = None
            if asc_planet:
                nakshatra_name = asc_planet.nakshatra.name if hasattr(asc_planet.nakshatra, 'name') else str(asc_planet.nakshatra)
                nakshatra_pada = asc_planet.nakshatra.pada if hasattr(asc_planet.nakshatra, 'pada') else None
            
            # If not found, calculate from longitude
            if not nakshatra_name:
                nakshatra_number = int((longitude * 27) / 360) + 1
                nakshatra_pada = int(((longitude * 27) % 360) / 3.333333) % 4 + 1
                nakshatra_names = [
                    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
                    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
                    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
                    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
                    "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
                    "Uttara Bhadrapada", "Revati"
                ]
                nakshatra_name = nakshatra_names[nakshatra_number - 1] if 1 <= nakshatra_number <= 27 else "Unknown"
            
            result["points"] = {
                "ASC": {
                    "point_id": "ASC",
                    "point_type": "ascendant",
                    "sign": sign_name,
                    "sign_index": sign_index,
                    "longitude": longitude,
                    "longitude_in_sign": longitude_in_sign,
                    "nakshatra": {
                        "name": nakshatra_name,
                        "pada": nakshatra_pada
                    }
                }
            }
        
        result["bodies"] = bodies
        
        # Add authority for non-D1 charts
        if not is_d1:
            result["authority"] = {
                "scope": "divisional_only",
                "level": "non_override"
            }
            result["_warning"] = f"Never use this chart's Ascendant for natal identity. D1 only."
        
        return result
    
    def _build_timing_section(self, chart: ComprehensiveChart) -> Dict[str, Any]:
        """Build timing section (dashas, transits, varshaphal)."""
        timing = {}
        
        # Dasha systems
        if chart.dasha:
            timing["vimshottari"] = chart.dasha.vimshottari.model_dump(mode='json') if chart.dasha.vimshottari else None
            timing["yogini"] = chart.dasha.yogini.model_dump(mode='json') if hasattr(chart.dasha, 'yogini') and chart.dasha.yogini else None
            timing["chara"] = chart.dasha.chara.model_dump(mode='json') if hasattr(chart.dasha, 'chara') and chart.dasha.chara else None
        
        # Varshaphal with temporal scope warning
        if chart.varshaphal:
            timing["varshaphal"] = {
                **chart.varshaphal,
                "_temporal_scope": "annual",
                "_warning": "Positions are for solar return year only, not natal lifetime"
            }
        
        return timing
    
    def _build_indices(self, chart: ComprehensiveChart, charts_array: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Build convenience index lookups including chart_index_by_id."""
        # Build chart_index_by_id for easy array lookup
        chart_index_by_id = {}
        for idx, chart_item in enumerate(charts_array):
            chart_index_by_id[chart_item["chart_id"]] = idx
        
        return {
            "chart_index_by_id": chart_index_by_id,
            "planet_houses": self._build_planet_house_index(chart),
            "house_occupants": self._build_house_occupant_index(chart)
        }
    
    def _build_planet_house_index(self, chart: ComprehensiveChart) -> Dict[str, int]:
        """Quick lookup: planet -> house number in D1."""
        index = {}
        if chart.charts.d1_lagna:
            for planet in chart.charts.d1_lagna.planets:
                if planet.name != 'Ascendant':
                    index[planet.name] = planet.house
        return index
    
    def _build_house_occupant_index(self, chart: ComprehensiveChart) -> Dict[int, List[str]]:
        """Quick lookup: house -> planets in that house (D1)."""
        index = {i: [] for i in range(1, 13)}
        if chart.charts.d1_lagna:
            for planet in chart.charts.d1_lagna.planets:
                if planet.name != 'Ascendant':
                    index[planet.house].append(planet.name)
        return index
    
    
    def _build_validation_block(self, primary: Dict[str, Any], charts_array: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Build validation block with semantic checks (v2.1 spec).
        
        Checks:
        1. PRIMARY_EXISTS: Primary has D1 ascendant
        2. D1_ASC_POINT_EXISTS: D1 chart has points.ASC
        3. PRIMARY_MATCHES_D1: Primary matches D1 points.ASC
        4. CHART_ID_CONSISTENCY: chart_id references match
        5. NO_DUPLICATE_ASC_FIELDS: No Ascendant in bodies
        """
        checks = []
        
        # Check 1: PRIMARY_EXISTS
        primary_exists = (
            primary.get("anchors", {}).get("d1_lagna", {}).get("ascendant") is not None
            and primary["anchors"]["d1_lagna"]["ascendant"].get("sign") not in [None, "Unknown", ""]
            and primary["anchors"]["d1_lagna"]["ascendant"].get("longitude") not in [None, 0]
        )
        checks.append({
            "id": "PRIMARY_EXISTS",
            "ok": primary_exists,
            "message": "Primary section with D1 anchors exists" if primary_exists else "Missing or invalid D1 ascendant in primary"
        })
        
        # Check 2: D1_ASC_POINT_EXISTS
        d1_chart = next((c for c in charts_array if c["type"] == "D1"), None)
        d1_asc_point_exists = False
        if d1_chart and "points" in d1_chart and "ASC" in d1_chart["points"]:
            asc_point = d1_chart["points"]["ASC"]
            d1_asc_point_exists = (
                asc_point.get("sign") not in [None, "Unknown", ""]
                and asc_point.get("longitude") not in [None, 0]
            )
        checks.append({
            "id": "D1_ASC_POINT_EXISTS",
            "ok": d1_asc_point_exists,
            "message": "D1 chart has points.ASC" if d1_asc_point_exists else "Missing points.ASC in D1 chart"
        })
        
        # Check 3: PRIMARY_MATCHES_D1
        primary_matches_d1 = False
        if d1_chart and "points" in d1_chart and "ASC" in d1_chart["points"]:
            primary_asc = primary.get("anchors", {}).get("d1_lagna", {}).get("ascendant", {})
            d1_asc = d1_chart["points"]["ASC"]
            
            # Check sign and longitude match with tolerance
            primary_matches_d1 = (
                primary_asc.get("sign") == d1_asc.get("sign")
                and abs(primary_asc.get("longitude", 0) - d1_asc.get("longitude", -1)) < 0.000001
                and abs(primary_asc.get("longitude_in_sign", 0) - d1_asc.get("longitude_in_sign", -1)) < 0.000001
            )
        checks.append({
            "id": "PRIMARY_MATCHES_D1",
            "ok": primary_matches_d1,
            "message": "Primary ascendant matches D1 points.ASC exactly" if primary_matches_d1 else "Primary/D1 points.ASC mismatch"
        })
        
        # Check 4: CHART_ID_CONSISTENCY
        chart_id_consistent = False
        if d1_chart:
            primary_chart_id = primary.get("canonical_for_core", {}).get("chart_id")
            d1_chart_id = d1_chart.get("chart_id")
            chart_id_consistent = (primary_chart_id == d1_chart_id)
        checks.append({
            "id": "CHART_ID_CONSISTENCY",
            "ok": chart_id_consistent,
            "message": "Primary canonical chart_id matches D1 chart_id" if chart_id_consistent else "chart_id mismatch between primary and D1"
        })
        
        # Check 5: NO_DUPLICATE_ASC_FIELDS
        no_duplicates = True
        for chart_item in charts_array:
            # Check if Ascendant is in bodies (it shouldn't be)
            if "bodies" in chart_item:
                if "ASCENDANT" in chart_item["bodies"] or "ASC" in chart_item["bodies"]:
                    no_duplicates = False
                    break
        checks.append({
            "id": "NO_DUPLICATE_ASC_FIELDS",
            "ok": no_duplicates,
            "message": "No duplicate ascendant in bodies" if no_duplicates else "Found ascendant in bodies list"
        })
        
        # Overall status
        all_ok = all(c["ok"] for c in checks)
        
        return {
            "checks": checks,
            "status": "pass" if all_ok else "fail"
        }
    
    def _build_llm_contract(self) -> Dict[str, Any]:
        """
        Build LLM contract with static system instructions (v2.1 spec).
        
        This is the "how to read me" block for LLMs.
        Fixed: Use JSONPath for array access to charts[?(@.type=='D1')].points.ASC
        """
        return {
            "version": "1.0",
            "data_reading_rules": {
                "natal_ascendant_source_of_truth": "primary.anchors.d1_lagna.ascendant",
                "must_verify_match": {
                    "against": "charts[?(@.type=='D1')].points.ASC",  # Fixed: Valid JSONPath
                    "fields": ["sign", "sign_index", "longitude", "longitude_in_sign"],
                    "on_mismatch_error": "REJECT_FILE: PRIMARY_MISMATCH"
                },
                "must_ignore_other_ascendants": [
                    "legacy.raw_engine_output.charts.*.ascendant_sign",
                    "legacy.raw_engine_output.charts.*.ascendant",
                    "legacy.raw_engine_output.charts.*.planets[?(@.planet=='Ascendant')]",
                    "charts[?(@.type!='D1')].points.ASC",  # Ignore ASC from non-D1 charts
                    "charts[?(@.type!='D1')].ascendant_data"
                ],
                "never_infer_lagna_from": [
                    "charts[?(@.type=='D1')].bodies[*].house == 1"
                ],
                "missing_primary_behavior": {
                    "conditions": [
                        "primary is missing",
                        "primary.anchors.d1_lagna.ascendant is missing",
                        "primary.anchors.d1_lagna.ascendant.sign in ['Unknown', null, '']",
                        "primary.anchors.d1_lagna.ascendant.longitude in [0, null]"
                    ],
                    "error": "REJECT_FILE: MISSING_PRIMARY_ANCHORS"
                }
            }
        }
    
    def _build_legacy_block(self, chart: ComprehensiveChart) -> Dict[str, Any]:
        """
        Build legacy block with quarantined duplicates.
        
        All legacy ascendant/ascendant_sign fields go here.
        """
        return {
            "raw_engine_output": chart.model_dump(mode='json', exclude_none=True),
            "format_version": "1.0",
            "deprecated_fields": [
                "raw_engine_output.charts.*.ascendant_sign",
                "raw_engine_output.charts.*.ascendant",
                "raw_engine_output.charts.*.planets[?(@.name=='Ascendant')]",
                "raw_engine_output.*.houses.*.ascendant_sign"
            ],
            "_warning": "Fields in raw_engine_output are for backward compatibility only. Use primary block and charts[].ascendant_data instead."
        }
    
    def _get_sign_index(self, sign_name: str) -> int:
        """Convert sign name to index (1-12)."""
        signs = {
            'Aries': 1, 'Taurus': 2, 'Gemini': 3, 'Cancer': 4,
            'Leo': 5, 'Virgo': 6, 'Libra': 7, 'Scorpio': 8,
            'Sagittarius': 9, 'Capricorn': 10, 'Aquarius': 11, 'Pisces': 12
        }
        return signs.get(sign_name, 1)
    
    def get_format_version(self) -> str:
        return "2.1"
    
    def get_format_description(self) -> str:
        return "AI-optimized format with canonical primary block and disambiguated chart structure (ChatGPT v2.1 spec)"
