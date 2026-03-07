/**
 * TypeScript interfaces for REST API responses
 * 
 * These types define the data contracts between backend APIs and frontend UI.
 * Each interface corresponds to a specific REST API endpoint response.
 */

// ============= Common Types =============

export interface NakshatraInfo {
  name: string;
  number: number;
  pada: number;
}

export interface PlanetPosition {
  planet: string;
  longitude: number;
  longitude_in_sign: number;
  sign: string;
  house: number;
  nakshatra: NakshatraInfo;
  is_retrograde: boolean;
  dignity: string;
}

export interface SignInfo {
  sign: string;
  sign_index: number;
  longitude: number;
  longitude_in_sign: number;
}

// ============= Basic Chart API =============

export interface BasicChartResponse {
  metadata: {
    name: string;
    birth_datetime: string;
    location: string;
    ayanamsa: string;
  };
  ascendant: SignInfo;
  planets: PlanetPosition[];
  houses: number[];
}

// ============= Divisional Charts API =============

export interface DivisionalChartData {
  chart_type: string;
  chart_number: string;
  description: string;
  ascendant: SignInfo;
  planets: PlanetPosition[];
}

export interface DivisionalChartsResponse {
  charts: {
    [key: string]: DivisionalChartData;
  };
}

// ============= Dasha APIs =============

export interface DashaPeriod {
  planet: string;
  start_date: string;
  end_date: string;
  duration_years?: number;
  duration_days?: number;
  sub_periods?: DashaPeriod[];
}

export interface VimshottariDashaResponse {
  birth_balance: {
    planet: string;
    years_remaining: number;
    months_remaining: number;
    days_remaining: number;
  };
  mahadashas: DashaPeriod[];
  current_dasha: {
    mahadasha: string;
    antardasha: string;
    pratyantara?: string;
  };
}

export interface YoginiDashaResponse {
  current_dasha: {
    planet: string;
    start_date: string;
    end_date: string;
  };
  dasha_sequence: DashaPeriod[];
}

export interface CharaDashaResponse {
  current_dasha: {
    sign: string;
    start_date: string;
    end_date: string;
  };
  dasha_sequence: DashaPeriod[];
}

// ============= Ashtakavarga API =============

export interface PlanetAshtakavarga {
  planet: string;
  benefic_points: number[];
  total_points: number;
}

export interface AshtakavargaResponse {
  planets: PlanetAshtakavarga[];
  sarvashtakavarga: {
    house_points: number[];
    total: number;
  };
  predictions: {
    house: number;
    score: number;
    interpretation: string;
  }[];
}

// ============= Yogas API =============

export interface YogaDetection {
  name: string;
  type: string;
  strength: 'High' | 'Medium' | 'Low';
  planets_involved: string[];
  description: string;
  effects: string;
}

export interface YogasResponse {
  raj_yogas: YogaDetection[];
  dhana_yogas: YogaDetection[];
  mahapurusha_yogas: YogaDetection[];
  other_yogas: YogaDetection[];
  total_count: number;
}

// ============= Transits API =============

export interface TransitPlanet {
  planet: string;
  current_sign: string;
  current_house: number;
  natal_sign: string;
  aspect_to_natal: string[];
}

export interface TransitsResponse {
  transit_date: string;
  planets: TransitPlanet[];
  significant_transits: {
    planet: string;
    event: string;
    impact: string;
  }[];
}

export interface FutureTransitsResponse {
  start_date: string;
  end_date: string;
  predictions: {
    date: string;
    event: string;
    planets: string[];
    impact: string;
  }[];
}

// ============= Events API =============

export interface EventPrediction {
  event_type: string;
  probability: number;
  timing_window: {
    start: string;
    end: string;
  };
  indicators: string[];
  description: string;
}

export interface EventsResponse {
  predictions: EventPrediction[];
  favorable_periods: {
    start: string;
    end: string;
    description: string;
  }[];
}

// ============= KP Astrology API =============

export interface KPCusp {
  house: number;
  cusp_degree: number;
  sign: string;
  star_lord: string;
  sub_lord: string;
}

export interface KPSignificator {
  planet: string;
  houses_signified: number[];
  strength: number;
}

export interface KPAstrologyResponse {
  cusps: KPCusp[];
  significators: KPSignificator[];
  ruling_planets: {
    ascendant_lord: string;
    moon_star_lord: string;
    day_lord: string;
  };
}

// ============= Nadi Astrology APIs =============

export interface NadiAnalysisResponse {
  d60_analysis: {
    ascendant_sign: string;
    ascendant_nakshatra: string;
    deity: string;
    favorable_placements: number;
    challenging_placements: number;
  };
  pratyantara_dashas: DashaPeriod[];
  nadi_insights: string[];
}

export interface BinduSadhanaResponse {
  planets: {
    planet: string;
    bindu_points: number;
    benefic_points: number;
    malefic_points: number;
    strength: string;
  }[];
  total_benefic: number;
  total_malefic: number;
}

export interface KarakaAnalysisResponse {
  chara_karakas: {
    karaka: string;
    planet: string;
    degree: number;
  }[];
  sthira_karakas: {
    [key: string]: string;
  };
  relationships: string[];
}

export interface LongevityAnalysisResponse {
  ayur_category: 'Short' | 'Medium' | 'Long';
  estimated_span: {
    min_years: number;
    max_years: number;
  };
  indicators: {
    positive: string[];
    negative: string[];
  };
}

export interface NadiRemediesResponse {
  recommended_remedies: {
    type: string;
    description: string;
    timing: string;
  }[];
  mantras: string[];
  gemstones: string[];
  donations: string[];
}

export interface NadiTimingResponse {
  favorable_periods: {
    start: string;
    end: string;
    events: string[];
  }[];
  challenging_periods: {
    start: string;
    end: string;
    caution: string[];
  }[];
}

export interface NadiReferenceResponse {
  concepts: {
    term: string;
    definition: string;
    application: string;
  }[];
  techniques: string[];
}

// ============= Bhava Chart API =============

export interface BhavaAnalysis {
  house: number;
  sign: string;
  lord: string;
  planets: string[];
  strength: number;
  significations: string[];
  predictions: string;
}

export interface BhavaChartResponse {
  houses: BhavaAnalysis[];
  strongest_house: number;
  weakest_house: number;
}

// ============= Mrityu Bhaga API =============

export interface MrityuBhagaAnalysis {
  planet: string;
  longitude: number;
  mrityu_degree: number;
  is_afflicted: boolean;
  orb: number;
  remedies: string[];
}

export interface MrityuBhagaResponse {
  afflicted_planets: MrityuBhagaAnalysis[];
  total_afflictions: number;
  severity: 'High' | 'Medium' | 'Low' | 'None';
}

// ============= Aragala API =============

export interface AragalaAnalysis {
  house: number;
  aragala_from: number[];
  virodharagala_from: number[];
  net_influence: string;
  interpretation: string;
}

export interface AragalaResponse {
  houses: AragalaAnalysis[];
  significant_aragalas: {
    house: number;
    type: string;
    impact: string;
  }[];
}

// ============= Dagdha Lagna API =============

export interface DagdhaLagnaResponse {
  is_dagdha: boolean;
  lagnas_checked: {
    lagna_type: string;
    sign: string;
    nakshatra: string;
    is_dagdha: boolean;
  }[];
  recommendation: string;
  alternative_times?: string[];
}

// ============= Varshaphal API =============

export interface VarshaphalResponse {
  year: number;
  solar_return_date: string;
  muntha: {
    sign: string;
    house: number;
  };
  varshesh: {
    planet: string;
    reason: string;
  };
  year_predictions: {
    area: string;
    prediction: string;
    strength: number;
  }[];
  tajika_yogas: {
    name: string;
    planets: string[];
    effect: string;
  }[];
}

// ============= Matching API =============

export interface MatchingResponse {
  total_score: number;
  max_score: number;
  compatibility_level: string;
  kuta_scores: {
    kuta: string;
    score: number;
    max: number;
    description: string;
  }[];
  recommendations: string[];
  doshas: {
    type: string;
    present: boolean;
    remedy: string;
  }[];
}

// ============= Async Data Wrapper =============

export interface AsyncData<T> {
  loading: boolean;
  data: T | null;
  error: string | null;
}

// ============= Section State =============

export interface ChartSections {
  basicChart: AsyncData<BasicChartResponse>;
  divisionalCharts: AsyncData<DivisionalChartsResponse>;
  vimshottariDasha: AsyncData<VimshottariDashaResponse>;
  yoginiDasha: AsyncData<YoginiDashaResponse>;
  charaDasha: AsyncData<CharaDashaResponse>;
  ashtakavarga: AsyncData<AshtakavargaResponse>;
  yogas: AsyncData<YogasResponse>;
  transits: AsyncData<TransitsResponse>;
  futureTransits: AsyncData<FutureTransitsResponse>;
  events: AsyncData<EventsResponse>;
  kp: AsyncData<KPAstrologyResponse>;
  nadiAnalyze: AsyncData<NadiAnalysisResponse>;
  nadiBindu: AsyncData<BinduSadhanaResponse>;
  nadiKaraka: AsyncData<KarakaAnalysisResponse>;
  nadiLongevity: AsyncData<LongevityAnalysisResponse>;
  nadiRemedies: AsyncData<NadiRemediesResponse>;
  nadiTiming: AsyncData<NadiTimingResponse>;
  nadiReference: AsyncData<NadiReferenceResponse>;
  bhava: AsyncData<BhavaChartResponse>;
  mrityu: AsyncData<MrityuBhagaResponse>;
  aragala: AsyncData<AragalaResponse>;
  dagdha: AsyncData<DagdhaLagnaResponse>;
  varshaphal: AsyncData<VarshaphalResponse>;
  matching: AsyncData<MatchingResponse>;
}
