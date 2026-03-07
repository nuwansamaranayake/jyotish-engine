"""Chart metadata for AI disambiguation.

This module provides role, priority, and usage guidance for each divisional chart
to help AI systems understand which chart to use for which questions.
"""

CHART_METADATA = {
    'D1': {
        'role': 'natal_core',
        'priority': 1,
        'use_for': ['personality', 'health', 'general_life', 'overall_themes'],
        'ai_guidance': 'Primary chart - use this as foundation for all readings'
    },
    'D2': {
        'role': 'wealth_family',
        'priority': 3,
        'use_for': ['wealth', 'family', 'speech', 'food'],
        'ai_guidance': 'Analyze wealth accumulation and family matters'
    },
    'D3': {
        'role': 'siblings_courage',
        'priority': 3,
        'use_for': ['siblings', 'courage', 'short_journeys', 'neighbors', 'communication'],
        'ai_guidance': 'Analyze siblings relationships and personal courage'
    },
    'D4': {
        'role': 'property_assets',
        'priority': 4,
        'use_for': ['property', 'assets', 'mother', 'home', 'real_estate'],
        'ai_guidance': 'Analyze property ownership and fixed assets'
    },
    'D7': {
        'role': 'children_progeny',
        'priority': 3,
        'use_for': ['children', 'grandchildren', 'creativity', 'progeny'],
        'ai_guidance': 'Primary chart for children analysis'
    },
    'D9': {
        'role': 'marriage_soul',
        'priority': 2,
        'use_for': ['marriage', 'spouse', 'dharma', 'inner_strength', 'spiritual_growth'],
        'ai_guidance': 'Check D9 for marriage compatibility and spiritual growth'
    },
    'D10': {
        'role': 'career_profession',
        'priority': 2,
        'use_for': ['career', 'profession', 'status', 'work', 'reputation', 'achievements'],
        'ai_guidance': 'Primary chart for career analysis'
    },
    'D12': {
        'role': 'parents_ancestry',
        'priority': 3,
        'use_for': ['parents', 'ancestry', 'past_life', 'inheritance'],
        'ai_guidance': 'Analyze parental influences and past life'
    },
    'D16': {
        'role': 'vehicles_comforts',
        'priority': 4,
        'use_for': ['vehicles', 'conveyances', 'comforts', 'luxuries', 'happiness'],
        'ai_guidance': 'Analyze material comforts and happiness levels'
    },
    'D20': {
        'role': 'spiritual_worship',
        'priority': 4,
        'use_for': ['spirituality', 'worship', 'religious_pursuits', 'mantras'],
        'ai_guidance': 'Analyze spiritual development and worship practices'
    },
    'D24': {
        'role': 'education_learning',
        'priority': 3,
        'use_for': ['education', 'learning', 'knowledge', 'academic_success'],
        'ai_guidance': 'Primary chart for education analysis'
    },
    'D27': {
        'role': 'strengths_weaknesses',
        'priority': 4,
        'use_for': ['strengths', 'weaknesses', 'hidden_traits', 'inner_nature'],
        'ai_guidance': 'Analyze inherent strengths and hidden weaknesses'
    },
    'D30': {
        'role': 'misfortunes_evil',
        'priority': 4,
        'use_for': ['misfortunes', 'evils', 'afflictions', 'troubles'],
        'ai_guidance': 'Analyze potential misfortunes and protective measures'
    },
    'D40': {
        'role': 'auspiciousness',
        'priority': 4,
        'use_for': ['auspiciousness', 'good_bad_effects', 'maternal_relatives'],
        'ai_guidance': 'Analyze overall auspiciousness and maternal family'
    },
    'D45': {
        'role': 'general_wellbeing',
        'priority': 4,
        'use_for': ['general_wellbeing', 'character', 'conduct', 'overall_prosperity'],
        'ai_guidance': 'Analyze general character and wellbeing'
    },
    'D60': {
        'role': 'deep_karma',
        'priority': 5,
        'use_for': ['past_life', 'subtle_karma', 'deep_analysis', 'soul_lessons'],
        'ai_guidance': 'Advanced chart - use only for deep karmic analysis',
        'ai_warning': '⚠️ DO NOT use D60 Ascendant for natal personality readings'
    }
}


def get_chart_metadata(chart_type: str) -> dict:
    """
    Get metadata for a chart type.
    
    Args:
        chart_type: Chart type like 'D1', 'D9', 'D10', etc.
        
    Returns:
        Dictionary with role, priority, use_for, and guidance fields.
        Empty dict if chart type not found.
    """
    return CHART_METADATA.get(chart_type.upper(), {})


def get_all_chart_types() -> list:
    """Get list of all defined chart types."""
    return list(CHART_METADATA.keys())


def get_charts_by_priority(priority: int) -> list:
    """
    Get all charts with a specific priority level.
    
    Args:
        priority: Priority level (1-5)
        
    Returns:
        List of chart types with that priority
    """
    return [
        chart_type 
        for chart_type, metadata in CHART_METADATA.items() 
        if metadata.get('priority') == priority
    ]


def get_charts_for_topic(topic: str) -> list:
    """
    Get all charts relevant for a specific topic.
    
    Args:
        topic: Topic like 'marriage', 'career', 'wealth', etc.
        
    Returns:
        List of chart types that should be analyzed for this topic
    """
    relevant_charts = []
    topic_lower = topic.lower()
    
    for chart_type, metadata in CHART_METADATA.items():
        use_for = metadata.get('use_for', [])
        if topic_lower in [item.lower() for item in use_for]:
            relevant_charts.append(chart_type)
    
    return relevant_charts
