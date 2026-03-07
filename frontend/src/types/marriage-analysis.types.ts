/**
 * TypeScript Type Definitions for Marriage Analysis API
 */

export interface MarriageAnalysisRequest {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa?: string;
  include_timing_windows?: boolean;
  timing_years_ahead?: number;
}

export interface LayerScore {
  layer: string;
  score: number;
  max_score: number;
  details: Record<string, any>;
  interpretation: string;
}

export interface ConfidenceAnalysis {
  total_score: number;
  level: 'Very High' | 'Good' | 'Moderate' | 'Challenging';
  verdict: string;
  interpretation: string;
  layer_scores: LayerScore[];
  badges: string[];
  strengths: string[];
  challenges: string[];
  recommendations: string[];
}

export interface KujaDosha {
  present: boolean;
  severity: 'None' | 'Low' | 'Medium' | 'High';
  mars_d1_house: number;
  mars_d1_sign: string;
  mars_d1_dignity: string;
  mars_d9_house: number;
  mars_d9_sign: string;
  mitigations: string[];
  recommendation: string;
  note: string;
}

export interface BirthTimeSensitivity {
  lagna_degree: number;
  sign_boundary_risk: 'High' | 'Medium' | 'Low';
  sign_boundary_note: string;
  d9_sensitivity: 'High' | 'Medium' | 'Low';
  planets_near_d9_boundaries: string[];
  d60_sensitivity: string;
  timing_confidence: 'High' | 'Medium' | 'Low';
  confidence_note: string;
  rectification_recommended: boolean;
  rectification_score: number | null;
}

export interface TimingWindow {
  start_date: string;
  end_date: string;
  systems_supporting: string[];
  convergence_strength: 'Very Strong' | 'Strong' | 'Moderate' | 'Weak';
  confidence_score: number;
  description: string;
  key_factors: string[];
}

export interface TimingWindows {
  high_probability: TimingWindow[];
  moderate_probability: TimingWindow[];
  strongest_window: TimingWindow | null;
  convergence_found: boolean;
}

export interface MarriageAnalysisResponse {
  success: boolean;
  message: string;
  metadata: {
    name: string;
    birth_datetime: string;
    location: string;
    coordinates: {
      latitude: number;
      longitude: number;
    };
    timezone: string;
    ayanamsa: string;
    calculated_on: string;
    analysis_version: string;
  };
  confidence: ConfidenceAnalysis;
  kuja_dosha: KujaDosha;
  birth_time_sensitivity: BirthTimeSensitivity;
  timing_windows: TimingWindows | null;
  timing_windows_note?: string;
}

export interface MarriageAnalysisHealthCheck {
  status: string;
  service: string;
  version: string;
  features: string[];
}
