"""
Nadi Karmic Themes - 150 Themes Database

Contains the 150 karmic themes used in Nadi astrology, organized into
logical categories. Each theme represents a specific karmic pattern,
lesson, or life area.

Categories:
1. Spiritual Evolution (Themes 1-20)
2. Material Foundations (Themes 21-40)
3. Relationships & Connections (Themes 41-60)
4. Knowledge & Wisdom (Themes 61-80)
5. Action & Karma (Themes 81-100)
6. Transformation & Growth (Themes 101-120)
7. Service & Dharma (Themes 121-140)
8. Completion & Liberation (Themes 141-150)
"""

from typing import Dict, List


# Special amsha definitions
SPECIAL_AMSHAS = {
    'Kalpavriksha': {
        'amshas': [15, 30, 45, 60, 75, 90, 105, 120, 135, 150],
        'description': 'Wish-fulfilling amshas - desires manifest easily',
        'power': 'Fulfillment of desires',
        'remedies': ['Gratitude practices', 'Charity', 'Conscious intention']
    },
    'Raja Yoga': {
        'amshas': [5, 10, 25, 30, 45, 60, 75, 90, 105, 120, 135, 150],
        'description': 'Royal combination - power, authority, and leadership',
        'power': 'Leadership and recognition',
        'remedies': ['Righteous governance', 'Ethical leadership', 'Service to society']
    },
    'Moksha': {
        'amshas': [30, 60, 90, 120, 150],
        'description': 'Liberation amshas - spiritual awakening potential',
        'power': 'Spiritual liberation',
        'remedies': ['Meditation', 'Study of scriptures', 'Detachment']
    },
    'Pushkara': {
        'description': 'Highly auspicious - purity and prosperity',
        'power': 'Prosperity and success',
        'remedies': ['Ritual purity', 'Sacred bathing', 'Mantras']
    },
    'Amrita': {
        'amshas': [25, 50, 75, 100, 125, 150],
        'description': 'Nectar of immortality - healing and rejuvenation',
        'power': 'Healing and longevity',
        'remedies': ['Healing practices', 'Ayurvedic remedies', 'Sacred herbs']
    }
}


def _generate_themes() -> Dict[str, Dict]:
    """
    Generate 150 karmic themes organized by category.
    
    Returns:
        Dictionary mapping theme keys to theme data
    """
    themes = {}
    
    # Category 1: Spiritual Evolution (1-20)
    spiritual_themes = [
        ("Spiritual Awakening", "Beginning of spiritual journey and inner awareness"),
        ("Divine Connection", "Strengthening bond with higher consciousness"),
        ("Inner Peace", "Cultivation of tranquility and mental stillness"),
        ("Meditation Mastery", "Deep meditative states and spiritual practices"),
        ("Intuitive Development", "Awakening of sixth sense and inner knowing"),
        ("Karmic Release", "Liberation from past karmic patterns"),
        ("Sacred Knowledge", "Access to esoteric wisdom and ancient truths"),
        ("Devotion Path", "Bhakti and surrender to divine will"),
        ("Yogic Attainment", "Mastery of yoga and spiritual disciplines"),
        ("Guru Blessing", "Guidance from spiritual teachers and mentors"),
        ("Temple Connections", "Sacred spaces and pilgrimage energy"),
        ("Mantra Power", "Sound vibrations and sacred chanting"),
        ("Kundalini Rise", "Awakening of primal spiritual energy"),
        ("Third Eye Opening", "Enhanced spiritual perception"),
        ("Soul Purpose", "Recognition of life mission"),
        ("Cosmic Consciousness", "Universal awareness expansion"),
        ("Moksha Preparation", "Steps toward final liberation"),
        ("Past Life Memories", "Access to previous incarnations"),
        ("Spiritual Service", "Channeling divine energy for others"),
        ("Enlightenment Seeds", "Early stages of supreme realization"),
    ]
    
    for i, (name, desc) in enumerate(spiritual_themes, 1):
        themes[f"THEME_{i:03d}"] = {
            'name': name,
            'description': desc,
            'category': 'Spiritual',
            'positive': [
                'Enhanced spiritual awareness',
                'Inner peace and clarity',
                'Connection to higher realms'
            ],
            'challenging': [
                'May feel disconnected from material world',
                'Need for solitude and retreat',
                'Misunderstood by others'
            ],
            'remedies': [
                'Daily meditation practice',
                'Study spiritual texts',
                'Visit sacred places'
            ]
        }
    
    # Category 2: Material Foundations (21-40)
    material_themes = [
        ("Wealth Accumulation", "Building financial security and resources"),
        ("Property Acquisition", "Land, homes, and real estate gains"),
        ("Business Success", "Commercial ventures and enterprise"),
        ("Career Establishment", "Professional foundation and advancement"),
        ("Resource Management", "Wise use of material assets"),
        ("Financial Intelligence", "Money wisdom and investment"),
        ("Luxury Comforts", "Enjoyment of material pleasures"),
        ("Inheritance Gains", "Ancestral wealth and legacy"),
        ("Market Success", "Trade and commerce prosperity"),
        ("Agricultural Prosperity", "Land and farming success"),
        ("Vehicle Acquisition", "Transportation and mobility"),
        ("Material Security", "Stable foundation in physical world"),
        ("Asset Protection", "Safeguarding wealth and property"),
        ("Economic Growth", "Expansion of material resources"),
        ("Professional Recognition", "Career achievements and honors"),
        ("Commercial Networks", "Business connections and partnerships"),
        ("Financial Freedom", "Liberation from money worries"),
        ("Material Dharma", "Righteous wealth creation"),
        ("Prosperity Consciousness", "Abundant mindset and manifestation"),
        ("Wealth Distribution", "Sharing resources generously"),
    ]
    
    for i, (name, desc) in enumerate(material_themes, 21):
        themes[f"THEME_{i:03d}"] = {
            'name': name,
            'description': desc,
            'category': 'Material',
            'positive': [
                'Financial stability and growth',
                'Material comforts and security',
                'Professional success'
            ],
            'challenging': [
                'Attachment to possessions',
                'Fear of loss',
                'Material focus over spiritual'
            ],
            'remedies': [
                'Charity and donation',
                'Gratitude practices',
                'Balanced approach to wealth'
            ]
        }
    
    # Category 3: Relationships & Connections (41-60)
    relationship_themes = [
        ("Soul Mate Union", "Deep karmic partnership and true love"),
        ("Family Harmony", "Peace and unity in domestic sphere"),
        ("Marital Bliss", "Successful marriage and partnership"),
        ("Children Blessing", "Joy and growth through offspring"),
        ("Sibling Bonds", "Strong connections with brothers/sisters"),
        ("Friendship Circles", "Supportive social networks"),
        ("Romantic Love", "Passionate relationships and attraction"),
        ("Parental Grace", "Blessings from mother and father"),
        ("Community Integration", "Belonging to social groups"),
        ("Ancestral Connections", "Links to family lineage"),
        ("Mentor Relationships", "Guidance from elders and teachers"),
        ("Partnership Success", "Business and life collaborations"),
        ("Social Recognition", "Acceptance and respect from society"),
        ("Emotional Bonds", "Deep heart connections"),
        ("Companionship", "Lasting friendships and support"),
        ("Family Legacy", "Honoring family traditions"),
        ("Relationship Healing", "Mending broken connections"),
        ("Divine Marriage", "Spiritual union and sacred partnership"),
        ("Collective Harmony", "Peace in group dynamics"),
        ("Unconditional Love", "Pure love without expectations"),
    ]
    
    for i, (name, desc) in enumerate(relationship_themes, 41):
        themes[f"THEME_{i:03d}"] = {
            'name': name,
            'description': desc,
            'category': 'Relationships',
            'positive': [
                'Deep emotional connections',
                'Supportive relationships',
                'Love and harmony'
            ],
            'challenging': [
                'Codependency patterns',
                'Boundary issues',
                'Emotional vulnerability'
            ],
            'remedies': [
                'Communication practices',
                'Relationship counseling',
                'Self-love cultivation'
            ]
        }
    
    # Category 4: Knowledge & Wisdom (61-80)
    knowledge_themes = [
        ("Higher Education", "Advanced learning and academic excellence"),
        ("Scholarly Pursuits", "Research and intellectual achievement"),
        ("Teaching Mastery", "Ability to educate and guide others"),
        ("Philosophical Understanding", "Deep contemplation of life truths"),
        ("Scientific Discovery", "Innovation and breakthrough knowledge"),
        ("Artistic Expression", "Creative wisdom and aesthetic sense"),
        ("Ancient Wisdom", "Access to traditional knowledge"),
        ("Foreign Languages", "Multilingual abilities and cultural bridge"),
        ("Legal Acumen", "Understanding of law and justice"),
        ("Medical Knowledge", "Healing arts and health sciences"),
        ("Astrological Insight", "Vedic and cosmic understanding"),
        ("Technical Expertise", "Mastery of modern technologies"),
        ("Literary Skills", "Writing and communication excellence"),
        ("Musical Talent", "Rhythmic and melodic gifts"),
        ("Mathematical Ability", "Numeric and logical thinking"),
        ("Cultural Intelligence", "Understanding diverse traditions"),
        ("Historical Wisdom", "Learning from past civilizations"),
        ("Environmental Awareness", "Ecological and nature wisdom"),
        ("Strategic Thinking", "Planning and tactical intelligence"),
        ("Universal Knowledge", "Integration of all learning"),
    ]
    
    for i, (name, desc) in enumerate(knowledge_themes, 61):
        themes[f"THEME_{i:03d}"] = {
            'name': name,
            'description': desc,
            'category': 'Knowledge',
            'positive': [
                'Intellectual excellence',
                'Learning opportunities',
                'Wisdom and understanding'
            ],
            'challenging': [
                'Overthinking tendency',
                'Analysis paralysis',
                'Disconnection from feeling'
            ],
            'remedies': [
                'Balanced study schedules',
                'Practical application of knowledge',
                'Integration of heart and mind'
            ]
        }
    
    # Category 5: Action & Karma (81-100)
    action_themes = [
        ("Dynamic Energy", "Powerful action-taking ability"),
        ("Courageous Deeds", "Bravery and fearless action"),
        ("Athletic Prowess", "Physical strength and sports"),
        ("Military Excellence", "Strategic combat and defense"),
        ("Leadership Actions", "Taking charge and initiative"),
        ("Competitive Success", "Winning and achievement drive"),
        ("Quick Decisions", "Rapid response and agility"),
        ("Pioneering Spirit", "Breaking new ground"),
        ("Mechanical Skill", "Technical and hands-on ability"),
        ("Surgical Precision", "Exact and focused action"),
        ("Athletic Competition", "Sports and physical contests"),
        ("Martial Training", "Disciplined physical practices"),
        ("Emergency Response", "Crisis management ability"),
        ("Direct Communication", "Straight-forward expression"),
        ("Physical Transformation", "Body development and fitness"),
        ("Assertive Power", "Standing up and defending"),
        ("Passion Projects", "Driven creative endeavors"),
        ("Risk Taking", "Bold moves and calculated gambles"),
        ("Protective Actions", "Defending loved ones"),
        ("Karmic Clearing", "Active resolution of past deeds"),
    ]
    
    for i, (name, desc) in enumerate(action_themes, 81):
        themes[f"THEME_{i:03d}"] = {
            'name': name,
            'description': desc,
            'category': 'Action',
            'positive': [
                'Dynamic energy and drive',
                'Achievement and success',
                'Courage and strength'
            ],
            'challenging': [
                'Impulsiveness',
                'Aggression tendencies',
                'Burnout from overactivity'
            ],
            'remedies': [
                'Cooling practices',
                'Patience cultivation',
                'Strategic rest periods'
            ]
        }
    
    # Category 6: Transformation & Growth (101-120)
    transformation_themes = [
        ("Death and Rebirth", "Profound transformation cycles"),
        ("Crisis Mastery", "Growth through challenges"),
        ("Occult Knowledge", "Hidden wisdom and mysteries"),
        ("Psychological Depth", "Deep self-understanding"),
        ("Regeneration Power", "Healing and renewal"),
        ("Sexual Energy", "Kundalini and creative force"),
        ("Research Abilities", "Investigative and discovery skills"),
        ("Inheritance Wisdom", "Learning from ancestors"),
        ("Shared Resources", "Joint ventures and partnerships"),
        ("Transformative Relationships", "Connections that change you"),
        ("Shadow Integration", "Embracing dark aspects"),
        ("Therapeutic Skills", "Healing others' traumas"),
        ("Mystical Experiences", "Altered states and visions"),
        ("Power Dynamics", "Understanding control and surrender"),
        ("Alchemical Change", "Transmuting lead into gold"),
        ("Phoenix Rising", "Rising from ashes stronger"),
        ("Deep Healing", "Core wound resolution"),
        ("Tantric Practices", "Sacred sexuality and energy"),
        ("Scorpionic Intensity", "Depth and passion"),
        ("Rebirth Initiation", "Major life transitions"),
    ]
    
    for i, (name, desc) in enumerate(transformation_themes, 101):
        themes[f"THEME_{i:03d}"] = {
            'name': name,
            'description': desc,
            'category': 'Transformation',
            'positive': [
                'Deep transformation',
                'Psychological growth',
                'Healing powers'
            ],
            'challenging': [
                'Intense emotional experiences',
                'Crisis periods',
                'Letting go difficulties'
            ],
            'remedies': [
                'Therapeutic support',
                'Sacred rituals',
                'Ancestor veneration'
            ]
        }
    
    # Category 7: Service & Dharma (121-140)
    service_themes = [
        ("Selfless Service", "Seva and helping others"),
        ("Healing Professions", "Medical and therapeutic work"),
        ("Social Work", "Community service and outreach"),
        ("Environmental Care", "Protecting nature and animals"),
        ("Teaching Service", "Educating underprivileged"),
        ("Charitable Acts", "Giving to those in need"),
        ("Animal Welfare", "Care for creatures"),
        ("Humanitarian Work", "Global service missions"),
        ("Nursing Care", "Tending to sick and elderly"),
        ("Spiritual Teaching", "Guiding others on path"),
        ("Counseling Skills", "Supporting mental health"),
        ("Volunteering Spirit", "Free service to community"),
        ("Dharmic Duties", "Fulfilling righteous obligations"),
        ("Servant Leadership", "Leading through service"),
        ("Hospice Work", "Care for dying"),
        ("Disaster Relief", "Emergency humanitarian aid"),
        ("Youth Mentoring", "Guiding next generation"),
        ("Elder Care", "Respecting and serving elders"),
        ("Prison Ministry", "Rehabilitation and redemption"),
        ("Karma Yoga", "Action without attachment to results"),
    ]
    
    for i, (name, desc) in enumerate(service_themes, 121):
        themes[f"THEME_{i:03d}"] = {
            'name': name,
            'description': desc,
            'category': 'Service',
            'positive': [
                'Fulfillment through giving',
                'Karmic merit',
                'Spiritual growth'
            ],
            'challenging': [
                'Martyrdom tendencies',
                'Burnout from over-giving',
                'Boundary issues'
            ],
            'remedies': [
                'Self-care practices',
                'Healthy boundaries',
                'Balanced giving'
            ]
        }
    
    # Category 8: Completion & Liberation (141-150)
    completion_themes = [
        ("Life Review", "Reflecting on journey and lessons"),
        ("Karmic Completion", "Finishing unfinished business"),
        ("Spiritual Maturity", "Wisdom of experience"),
        ("Legacy Building", "Creating lasting impact"),
        ("Detachment Mastery", "Freedom from attachments"),
        ("Moksha Threshold", "Approaching liberation"),
        ("Final Surrender", "Ultimate letting go"),
        ("Universal Love", "Unconditional compassion for all"),
        ("Transcendence", "Beyond duality and separation"),
        ("Eternal Peace", "Supreme tranquility and liberation"),
    ]
    
    for i, (name, desc) in enumerate(completion_themes, 141):
        themes[f"THEME_{i:03d}"] = {
            'name': name,
            'description': desc,
            'category': 'Completion',
            'positive': [
                'Life wisdom',
                'Spiritual maturity',
                'Liberation potential'
            ],
            'challenging': [
                'Fear of endings',
                'Resistance to change',
                'Attachment to identity'
            ],
            'remedies': [
                'Acceptance practices',
                'Death meditation',
                'Liberation rituals'
            ]
        }
    
    return themes


# Generate and store themes
KARMIC_THEMES = _generate_themes()


def get_theme_interpretation(theme_number: int) -> Dict:
    """
    Get detailed interpretation for a theme number.
    
    Args:
        theme_number: Theme number (1-150)
        
    Returns:
        Complete theme dictionary
    """
    theme_key = f"THEME_{theme_number:03d}"
    return KARMIC_THEMES.get(theme_key, {})


def get_special_amsha_flags(amsha_number: int) -> List[str]:
    """
    Get special amsha flags for an amsha number.
    
    Args:
        amsha_number: Amsha number (1-150)
        
    Returns:
        List of special flag names
    """
    flags = []
    
    for flag_name, flag_data in SPECIAL_AMSHAS.items():
        if 'amshas' in flag_data and amsha_number in flag_data['amshas']:
            flags.append(flag_name)
    
    return flags


def get_themes_by_category(category: str) -> List[Dict]:
    """
    Get all themes in a specific category.
    
    Args:
        category: Category name (Spiritual, Material, etc.)
        
    Returns:
        List of theme dictionaries
    """
    return [
        {**theme, 'number': int(key.split('_')[1])}
        for key, theme in KARMIC_THEMES.items()
        if theme.get('category') == category
    ]


# Update nadi_config with themes
from .nadi_config import NADI_THEMES
NADI_THEMES.update(KARMIC_THEMES)
