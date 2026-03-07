/**
 * KP Astrology Display Component
 * 
 * Displays Krishnamurti Paddhati (KP) astrology analysis
 * Uses API_BASE from environment or auto-detected URL
 */

import React, { useState, useEffect } from 'react';
import { Star, Target, Home, Calendar, TrendingUp, AlertCircle, Info, Loader2 } from 'lucide-react';
import axios from 'axios';

interface BirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
}

interface KPAstrologyDisplayProps {
  kpData?: KPAnalysis | null;
  birthData?: BirthData;
}

interface KPNakshatraInfo {
  index: number;
  name: string;
  lord: string;
  pada: number;
  longitude: number;
}

interface StarLordBalance {
  years: number;
  months: number;
  days: number;
  total_days: number;
}

interface KPSubLordPosition {
  longitude: number;
  sign: number;
  sign_name: string;
  degree_in_sign: number;
  nakshatra: KPNakshatraInfo;
  star_lord: string;
  sub_lord: string;
  sub_sub_lord: string;
  star_lord_balance: StarLordBalance;
  kp_number: number;
}

interface KPPlanetPosition {
  planet: string;
  kp_position: KPSubLordPosition;
  house: number;
  significations: number[];
  strong_significations: number[];
}

interface KPHouseCusp {
  house_number: number;
  cusp_longitude: number;
  sign: number;
  sign_name: string;
  degree_in_sign: number;
  star_lord: string;
  sub_lord: string;
  sub_sub_lord: string;
  nakshatra: KPNakshatraInfo;
  kp_number: number;
}

interface KPHouseSystem {
  cusps: { [key: string]: KPHouseCusp };
  ascendant: KPSubLordPosition;
  mc: number;
  house_system: string;
  ayanamsa: string;
}

interface KPSignificatorRules {
  rule1_planets: string[];
  rule2_planets: string[];
  rule3_planets: string[];
  rule4_planets: string[];
  rule5_planets: string[];
  rule6_planets: string[];
  rule7_planets: string[];
}

interface KPHouseSignificators {
  house_number: number;
  cusp_sub_lord: string;
  rules_breakdown: KPSignificatorRules;
  all_significators: string[];
  strong_significators: string[];
}

interface KPSignificatorAnalysis {
  houses: { [key: string]: KPHouseSignificators };
  planet_significations: { [key: string]: number[] };
  planet_strong_significations: { [key: string]: number[] };
}

interface KPAnalysis {
  enabled: boolean;
  house_system: KPHouseSystem;
  planet_positions: { [key: string]: KPPlanetPosition };
  significators: KPSignificatorAnalysis;
  event_houses: {
    marriage: number[];
    career: number[];
    education: number[];
    wealth: number[];
    children: number[];
    travel: number[];
    health: number[];
    spirituality: number[];
  };
  current_dasha_analysis?: any;
  comparison_with_vedic?: any;
  metadata: {
    system: string;
    version: string;
    sub_divisions: number;
    house_system: string;
    ayanamsa: string;
    calculation_timestamp: string;
  };
}

const KP_API_BASE = import.meta.env.VITE_API_URL
    || (window.location.hostname === 'localhost'
        ? 'http://localhost:8000'
        : `${window.location.origin}/api`);
const KP_LOCAL_API = `${KP_API_BASE}/api/v1`;

export const KPAstrologyDisplay: React.FC<KPAstrologyDisplayProps> = ({ kpData: propsKPData, birthData }) => {
  const [kpData, setKPData] = useState<KPAnalysis | null>(propsKPData || null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedView, setSelectedView] = useState<'sublords' | 'cusps' | 'significators' | 'insights'>('sublords');

  // If kpData is provided via props, use it directly
  useEffect(() => {
    if (propsKPData) {
      setKPData(propsKPData);
    } else if (birthData) {
      fetchKPAnalysis();
    }
  }, [propsKPData, birthData]);

  const fetchKPAnalysis = async () => {
    if (!birthData) return;
    
    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${KP_LOCAL_API}/kp/analyze`, {
        ...birthData,
        include_ruling_planets: true,
        include_house_significators: true
      }, {
        headers: {
          'Content-Type': 'application/json',
          // Add API key if required - will handle authentication gracefully
        }
      });

      console.log('✅ KP Analysis received:', response.data);
      setKPData(response.data);
    } catch (err: any) {
      console.error('❌ KP Analysis error:', err);
      setError(
        err.response?.data?.detail || 
        err.message || 
        'Failed to fetch KP analysis from local backend'
      );
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center p-12">
        <Loader2 className="w-8 h-8 animate-spin text-blue-500" />
        <span className="ml-3 text-lg">Calculating KP Analysis...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6">
        <div className="flex items-start">
          <AlertCircle className="w-6 h-6 text-red-500 mt-1 mr-3 flex-shrink-0" />
          <div>
            <h3 className="text-lg font-semibold text-red-800 mb-2">KP Analysis Error</h3>
            <p className="text-red-700 mb-3">{error}</p>
            <p className="text-sm text-red-600">
              Make sure the backend API is running and accessible.
            </p>
            <button
              onClick={fetchKPAnalysis}
              className="mt-4 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (!kpData) {
    return null;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-lg p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold mb-2">🎯 KP Astrology Analysis</h2>
            <p className="text-purple-100">Krishnamurti Paddhati - Precise Predictive System</p>
          </div>
          <div className="text-right">
            <div className="text-sm text-purple-200">System Version</div>
            <div className="text-lg font-semibold">{kpData.metadata?.version || '1.0'}</div>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white rounded-lg shadow-md border border-gray-200 overflow-hidden">
        <div className="flex border-b border-gray-200">
          <button
            onClick={() => setSelectedView('sublords')}
            className={`flex-1 px-6 py-3 text-sm font-medium transition-colors ${
              selectedView === 'sublords'
                ? 'bg-purple-50 text-purple-700 border-b-2 border-purple-500'
                : 'text-gray-600 hover:bg-gray-50'
            }`}
          >
            <Star className="w-4 h-4 inline mr-2" />
            Planetary Sub-Lords
          </button>
          <button
            onClick={() => setSelectedView('cusps')}
            className={`flex-1 px-6 py-3 text-sm font-medium transition-colors ${
              selectedView === 'cusps'
                ? 'bg-purple-50 text-purple-700 border-b-2 border-purple-500'
                : 'text-gray-600 hover:bg-gray-50'
            }`}
          >
            <Home className="w-4 h-4 inline mr-2" />
            House Cusps
          </button>
          <button
            onClick={() => setSelectedView('significators')}
            className={`flex-1 px-6 py-3 text-sm font-medium transition-colors ${
              selectedView === 'significators'
                ? 'bg-purple-50 text-purple-700 border-b-2 border-purple-500'
                : 'text-gray-600 hover:bg-gray-50'
            }`}
          >
            <Target className="w-4 h-4 inline mr-2" />
            House Significators
          </button>
          <button
            onClick={() => setSelectedView('insights')}
            className={`flex-1 px-6 py-3 text-sm font-medium transition-colors ${
              selectedView === 'insights'
                ? 'bg-purple-50 text-purple-700 border-b-2 border-purple-500'
                : 'text-gray-600 hover:bg-gray-50'
            }`}
          >
            <Info className="w-4 h-4 inline mr-2" />
            KP Insights
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          {selectedView === 'sublords' && renderSubLords(kpData)}
          {selectedView === 'cusps' && renderCusps(kpData)}
          {selectedView === 'significators' && renderSignificators(kpData)}
          {selectedView === 'insights' && renderInsights(kpData)}
        </div>
      </div>

      {/* Ruling Planets Section */}
      {kpData.ruling_planets && (
        <div className="bg-gradient-to-br from-yellow-50 to-orange-50 rounded-lg p-6 border border-yellow-200">
          <h3 className="text-xl font-bold text-yellow-900 mb-4 flex items-center">
            <Calendar className="w-5 h-5 mr-2" />
            Ruling Planets (Most Important for Timing)
          </h3>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            <div>
              <div className="text-sm text-yellow-700">Day Lord</div>
              <div className="text-lg font-semibold text-yellow-900">{kpData.ruling_planets.day_lord}</div>
            </div>
            <div>
              <div className="text-sm text-yellow-700">Ascendant Lord</div>
              <div className="text-lg font-semibold text-yellow-900">{kpData.ruling_planets.ascendant_lord}</div>
            </div>
            <div>
              <div className="text-sm text-yellow-700">Ascendant Star Lord</div>
              <div className="text-lg font-semibold text-yellow-900">{kpData.ruling_planets.ascendant_star_lord}</div>
            </div>
            <div>
              <div className="text-sm text-yellow-700">Ascendant Sub-Lord</div>
              <div className="text-lg font-semibold text-yellow-900">{kpData.ruling_planets.ascendant_sub_lord}</div>
            </div>
            <div>
              <div className="text-sm text-yellow-700">Moon Star Lord</div>
              <div className="text-lg font-semibold text-yellow-900">{kpData.ruling_planets.moon_star_lord}</div>
            </div>
            <div>
              <div className="text-sm text-yellow-700">Moon Sub-Lord</div>
              <div className="text-lg font-semibold text-yellow-900">{kpData.ruling_planets.moon_sub_lord}</div>
            </div>
          </div>
        </div>
      )}

      {/* Footer Note */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 text-sm text-blue-800">
        <Info className="w-4 h-4 inline mr-2" />
        <strong>Note:</strong> This KP analysis uses the Jyotish Engine backend.
        KP provides precise timing through sub-lord theory and house significators.
      </div>
    </div>
  );
};

// Render Functions
function renderSubLords(kpData: KPAnalysis) {
  const planets = Object.entries(kpData.planet_positions || {});

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        Planetary Sub-Lords (249-fold Division)
      </h3>
      <div className="grid gap-4">
        {planets.map(([planetName, planetData]) => {
          const kp = planetData.kp_position;
          return (
            <div key={planetName} className="bg-gray-50 rounded-lg p-4 border border-gray-200 hover:border-purple-300 transition-colors">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h4 className="text-lg font-bold text-purple-700">{planetData.planet}</h4>
                  <p className="text-sm text-gray-600">
                    {kp.longitude.toFixed(4)}° in {kp.sign_name}
                  </p>
                </div>
                <div className="text-right">
                  <div className="text-xs text-gray-500">Sub-Lord</div>
                  <div className="text-lg font-bold text-indigo-600">{kp.sub_lord}</div>
                </div>
              </div>
              <div className="grid grid-cols-3 gap-3 text-sm">
                <div>
                  <div className="text-gray-500 text-xs mb-1">Star Lord</div>
                  <div className="font-semibold text-gray-800">{kp.star_lord}</div>
                </div>
                <div>
                  <div className="text-gray-500 text-xs mb-1">Nakshatra</div>
                  <div className="font-semibold text-gray-800">{kp.nakshatra.name} - Pada {kp.nakshatra.pada}</div>
                </div>
                <div>
                  <div className="text-gray-500 text-xs mb-1">Sub-Sub Lord</div>
                  <div className="font-semibold text-gray-800">{kp.sub_sub_lord || 'N/A'}</div>
                </div>
              </div>
              {planetData.significations && planetData.significations.length > 0 && (
                <div className="mt-3 pt-3 border-t border-gray-200">
                  <div className="text-xs text-gray-500 mb-1">Signifies Houses</div>
                  <div className="flex flex-wrap gap-2">
                    {planetData.significations.map((house) => (
                      <span key={house} className="px-2 py-1 bg-purple-100 text-purple-700 rounded text-xs font-medium">
                        House {house}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}

function renderCusps(kpData: KPAnalysis) {
  const cusps = Object.entries(kpData.house_system?.cusps || {}).sort((a, b) => 
    parseInt(a[0]) - parseInt(b[0])
  );

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        House Cusps with Sub-Lords (Placidus System)
      </h3>
      <div className="grid md:grid-cols-2 gap-4">
        {cusps.map(([houseNum, cusp]) => (
          <div key={houseNum} className="bg-gradient-to-br from-indigo-50 to-purple-50 rounded-lg p-4 border border-indigo-200">
            <div className="flex items-center justify-between mb-2">
              <h4 className="text-lg font-bold text-indigo-700">House {cusp.house_number}</h4>
              <div className="text-xs text-indigo-600 font-medium">{cusp.sign_name}</div>
            </div>
            <div className="text-sm text-gray-700 mb-3">
              Cusp: {cusp.cusp_longitude.toFixed(4)}° ({cusp.degree_in_sign.toFixed(2)}° in sign)
            </div>
            <div className="grid grid-cols-3 gap-2 text-xs">
              <div>
                <div className="text-gray-500 mb-1">Star Lord</div>
                <div className="font-semibold">{cusp.star_lord}</div>
              </div>
              <div>
                <div className="text-gray-500 mb-1">Sub-Lord</div>
                <div className="font-semibold text-purple-700">{cusp.sub_lord}</div>
              </div>
              <div>
                <div className="text-gray-500 mb-1">Nakshatra</div>
                <div className="font-semibold text-gray-800">{cusp.nakshatra.name}</div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function renderSignificators(kpData: KPAnalysis) {
  const significators = Object.entries(kpData.significators?.houses || {}).sort((a, b) =>
    parseInt(a[0]) - parseInt(b[0])
  );

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        House Significators (Planets Signifying Each House)
      </h3>
      <div className="space-y-3">
        {significators.map(([houseNum, houseData]) => (
          <div key={houseNum} className="bg-white rounded-lg p-4 border border-gray-300 hover:border-indigo-400 transition-colors">
            <div className="flex items-start justify-between mb-3">
              <div>
                <h4 className="text-lg font-bold text-indigo-700">House {houseData.house_number}</h4>
                <div className="text-xs text-purple-600 mt-1">
                  Cusp Sub-Lord: <span className="font-bold">{houseData.cusp_sub_lord}</span>
                </div>
              </div>
              <div className="text-sm text-gray-600">
                {houseData.all_significators?.length || 0} Significators
              </div>
            </div>
            <div className="space-y-2">
              {houseData.strong_significators && houseData.strong_significators.length > 0 && (
                <div>
                  <div className="text-xs text-gray-500 mb-1">Strong Significators (Rules 1-3) ⭐</div>
                  <div className="flex flex-wrap gap-2">
                    {houseData.strong_significators.map((planet, idx) => (
                      <span key={idx} className="px-3 py-1 bg-indigo-100 text-indigo-800 rounded-full text-sm font-bold">
                        {planet}
                      </span>
                    ))}
                  </div>
                </div>
              )}
              <div>
                <div className="text-xs text-gray-500 mb-1">All Significators (7 Rules)</div>
                <div className="flex flex-wrap gap-2">
                  {houseData.all_significators?.map((planet, idx) => (
                    <span key={idx} className="px-3 py-1 bg-gray-100 text-gray-800 rounded-full text-sm font-medium">
                      {planet}
                    </span>
                  )) || null}
                </div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function renderInsights(kpData: KPAnalysis) {
  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        KP System Information
      </h3>
      
      {/* Event Houses Reference */}
      {kpData.event_houses && (
        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-6 border border-blue-200">
          <h4 className="font-bold text-blue-900 mb-4">Life Event House Combinations</h4>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <div className="text-blue-700 font-semibold mb-1">Marriage</div>
              <div className="text-gray-700">Houses: {kpData.event_houses.marriage.join(', ')}</div>
            </div>
            <div>
              <div className="text-blue-700 font-semibold mb-1">Career</div>
              <div className="text-gray-700">Houses: {kpData.event_houses.career.join(', ')}</div>
            </div>
            <div>
              <div className="text-blue-700 font-semibold mb-1">Education</div>
              <div className="text-gray-700">Houses: {kpData.event_houses.education.join(', ')}</div>
            </div>
            <div>
              <div className="text-blue-700 font-semibold mb-1">Wealth</div>
              <div className="text-gray-700">Houses: {kpData.event_houses.wealth.join(', ')}</div>
            </div>
            <div>
              <div className="text-blue-700 font-semibold mb-1">Children</div>
              <div className="text-gray-700">Houses: {kpData.event_houses.children.join(', ')}</div>
            </div>
            <div>
              <div className="text-blue-700 font-semibold mb-1">Travel</div>
              <div className="text-gray-700">Houses: {kpData.event_houses.travel.join(', ')}</div>
            </div>
          </div>
        </div>
      )}

      {/* KP System Information */}
      <div className="mt-6 bg-purple-50 rounded-lg p-6 border border-purple-200">
        <h4 className="font-bold text-purple-900 mb-3">About KP System</h4>
        <div className="text-sm text-purple-800 space-y-2">
          <p>
            <strong>Krishnamurti Paddhati (KP)</strong> is a stellar astrology system that provides precise timing of events through:
          </p>
          <ul className="list-disc list-inside space-y-1 ml-2">
            <li><strong>Sub-Lord Theory:</strong> 249-fold division of the zodiac for precise analysis</li>
            <li><strong>House Significators:</strong> Planets that activate specific life areas</li>
            <li><strong>Ruling Planets:</strong> Most important planets for timing and prediction</li>
            <li><strong>Cusp Analysis:</strong> House cusps reveal the timing of events</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default KPAstrologyDisplay;
