export interface ArudhaPada {
  name: string;
  house_number: number;
  arudha_pada_house: number;
  arudha_pada_sign: string;
  arudha_pada_lord: string;
  planets_in_arudha: string[];
  signification: string;
  interpretation: string;
}

export interface ArudhaSystem {
  AL: ArudhaPada;
  A2: ArudhaPada;
  A3: ArudhaPada;
  A4: ArudhaPada;
  A5: ArudhaPada;
  A6: ArudhaPada;
  A7: ArudhaPada;
  A8: ArudhaPada;
  A9: ArudhaPada;
  A10: ArudhaPada;
  A11: ArudhaPada;
  A12: ArudhaPada;
  key_insights: string[];
  metadata: {
    system: string;
    method: string;
    calculated_at: string;
  };
}

export interface ArudhaResponse {
  success: boolean;
  chart_id: string | null;
  arudha_system: ArudhaSystem;
  metadata: {
    api_version: string;
    person: string;
    location: string;
  };
}

export interface ArudhaReference {
  concept: {
    name: string;
    meaning: string;
    purpose: string;
    origin: string;
    difference_from_house: string;
  };
  calculation: {
    method: string[];
    example: {
      house: number;
      lord: string;
      lord_position: number;
      distance: number;
      result: number;
      calculation: string;
      details: string;
    };
  };
  key_arudhas: Array<{
    name: string;
    importance: string;
    shows: string;
  }>;
  applications: string[];
  classical_sources: string[];
  modern_applications: string[];
}
