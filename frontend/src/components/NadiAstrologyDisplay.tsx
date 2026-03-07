/**
 * Nadi Astrology Display Component
 * 
 * Displays Nadi astrology karmic pattern analysis
 * Uses API_BASE from environment or auto-detected URL
 */

import React, { useState, useEffect } from 'react';
import { Star, Sparkles, Heart, Info, Loader2, AlertCircle, Moon } from 'lucide-react';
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

interface NadiAstrologyDisplayProps {
  nadiData?: NadiAnalysis | null;
  birthData?: BirthData;
}

interface NadiAmshaPosition {
  longitude: number;
  amsha_150: number;
  amsha_249: number;
  theme_number: number;
  theme_name: string;
  theme_description: string;
  theme_category: string;
  special_flags: string[];
  strength: number;
  positive_significations: string[];
  challenging_significations: string[];
  remedial_measures: string[];
}

interface NadiPlanetAmsha {
  planet: string;
  amsha_info: NadiAmshaPosition;
}

interface DominantTheme {
  theme_number: number;
  theme_name: string;
  planet_count: number;
  planets: string[];
  category: string;
}

interface NadiAnalysis {
  enabled: boolean;
  division_system: number;
  planet_amshas: { [key: string]: NadiPlanetAmsha };
  dominant_themes: DominantTheme[];
  special_amshas_present: string[];
  karmic_focus: string;
  spiritual_indicators: string[];
  material_indicators: string[];
  relationship_patterns: string[];
  metadata: {
    system: string;
    version: string;
    divisions: string;
    themes: number;
    calculation_timestamp: string;
  };
}

const NADI_API_BASE = import.meta.env.VITE_API_URL
    || (window.location.hostname === 'localhost'
        ? 'http://localhost:8000'
        : `${window.location.origin}/api`);
const NADI_LOCAL_API = `${NADI_API_BASE}/api/v1`;

export const NadiAstrologyDisplay: React.FC<NadiAstrologyDisplayProps> = ({ nadiData: propsNadiData, birthData }) => {
  const [nadiData, setNadiData] = useState<NadiAnalysis | null>(propsNadiData || null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [selectedView, setSelectedView] = useState<'nadis' | 'themes' | 'patterns' | 'insights'>('nadis');

  // If nadiData is provided via props, use it directly
  useEffect(() => {
    if (propsNadiData) {
      setNadiData(propsNadiData);
    } else if (birthData) {
      fetchNadiAnalysis();
    }
  }, [propsNadiData, birthData]);

  const fetchNadiAnalysis = async () => {
    if (!birthData) return;
    
    setLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${NADI_LOCAL_API}/nadi/analyze`, {
        ...birthData,
        division: 150,
        include_dominant_themes: true,
        top_themes_count: 5
      }, {
        headers: {
          'Content-Type': 'application/json',
          // Add API key if required - will handle authentication gracefully
        }
      });

      console.log('✅ Nadi Analysis received:', response.data);
      setNadiData(response.data);
    } catch (err: any) {
      console.error('❌ Nadi Analysis error:', err);
      setError(
        err.response?.data?.detail || 
        err.message || 
        'Failed to fetch Nadi analysis from local backend'
      );
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center p-12">
        <Loader2 className="w-8 h-8 animate-spin text-purple-500" />
        <span className="ml-3 text-lg">Calculating Nadi Analysis...</span>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6">
        <div className="flex items-start">
          <AlertCircle className="w-6 h-6 text-red-500 mt-1 mr-3 flex-shrink-0" />
          <div>
            <h3 className="text-lg font-semibold text-red-800 mb-2">Nadi Analysis Error</h3>
            <p className="text-red-700 mb-3">{error}</p>
            <p className="text-sm text-red-600">
              Make sure the backend API is running and accessible.
            </p>
            <button
              onClick={fetchNadiAnalysis}
              className="mt-4 px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
            >
              Retry
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (!nadiData) {
    return null;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-purple-700 via-pink-600 to-purple-700 text-white rounded-lg p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-2xl font-bold mb-2">🔮 Nadi Astrology Analysis</h2>
            <p className="text-purple-100">Ancient Karmic Pattern System - 150-Fold Division</p>
          </div>
          <div className="text-right">
            <div className="text-sm text-purple-200">Division System</div>
            <div className="text-lg font-semibold">{nadiData.division_system}-fold</div>
          </div>
        </div>
      </div>

      {/* Navigation Tabs */}
      <div className="bg-white rounded-lg shadow-md border border-gray-200 overflow-hidden">
        <div className="flex border-b border-gray-200">
          <button
            onClick={() => setSelectedView('nadis')}
            className={`flex-1 px-6 py-3 text-sm font-medium transition-colors ${
              selectedView === 'nadis'
                ? 'bg-purple-50 text-purple-700 border-b-2 border-purple-500'
                : 'text-gray-600 hover:bg-gray-50'
            }`}
          >
            <Moon className="w-4 h-4 inline mr-2" />
            Planetary Nadis
          </button>
          <button
            onClick={() => setSelectedView('themes')}
            className={`flex-1 px-6 py-3 text-sm font-medium transition-colors ${
              selectedView === 'themes'
                ? 'bg-purple-50 text-purple-700 border-b-2 border-purple-500'
                : 'text-gray-600 hover:bg-gray-50'
            }`}
          >
            <Sparkles className="w-4 h-4 inline mr-2" />
            Karmic Themes
          </button>
          <button
            onClick={() => setSelectedView('patterns')}
            className={`flex-1 px-6 py-3 text-sm font-medium transition-colors ${
              selectedView === 'patterns'
                ? 'bg-purple-50 text-purple-700 border-b-2 border-purple-500'
                : 'text-gray-600 hover:bg-gray-50'
            }`}
          >
            <Heart className="w-4 h-4 inline mr-2" />
            Life Patterns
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
            Nadi Insights
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          {selectedView === 'nadis' && renderNadis(nadiData)}
          {selectedView === 'themes' && renderThemes(nadiData)}
          {selectedView === 'patterns' && renderPatterns(nadiData)}
          {selectedView === 'insights' && renderInsights(nadiData)}
        </div>
      </div>

      {/* Karmic Focus Section */}
      <div className="bg-gradient-to-br from-pink-50 to-purple-50 rounded-lg p-6 border border-pink-200">
        <h3 className="text-xl font-bold text-purple-900 mb-4 flex items-center">
          <Star className="w-5 h-5 mr-2 text-yellow-500" />
          Your Karmic Focus
        </h3>
        <p className="text-purple-800 text-lg">{nadiData.karmic_focus}</p>
      </div>

      {/* Footer Note */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 text-sm text-blue-800">
        <Info className="w-4 h-4 inline mr-2" />
        <strong>Note:</strong> Nadi astrology reveals karmic patterns from ancient Tamil palm leaf manuscripts.
        This analysis uses the Jyotish Engine backend for 150-fold division calculations.
      </div>
    </div>
  );
};

// Render Functions
function renderNadis(nadiData: NadiAnalysis) {
  const planets = Object.entries(nadiData.planet_amshas || {});

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        Planetary Nadis (150-Fold Division)
      </h3>
      <div className="grid gap-4">
        {planets.map(([planetName, planetData]) => {
          const amsha = planetData.amsha_info;
          return (
            <div key={planetName} className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-lg p-4 border border-purple-200 hover:border-purple-400 transition-colors">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h4 className="text-lg font-bold text-purple-700">{planetData.planet}</h4>
                  <p className="text-sm text-gray-600">
                    Amsha {amsha.amsha_150} of 150 | Theme #{amsha.theme_number}
                  </p>
                </div>
                <div className="text-right">
                  <div className="text-xs text-purple-500 mb-1">Karmic Strength</div>
                  <div className="flex items-center gap-1">
                    {[...Array(5)].map((_, i) => (
                      <Star
                        key={i}
                        className={`w-4 h-4 ${
                          i < amsha.strength
                            ? 'fill-yellow-400 text-yellow-400'
                            : 'text-gray-300'
                        }`}
                      />
                    ))}
                  </div>
                </div>
              </div>

              {/* Theme Name and Category */}
              <div className="bg-white rounded-lg p-3 mb-3">
                <div className="font-bold text-purple-900 mb-1">{amsha.theme_name}</div>
                <div className="text-sm text-purple-700 mb-2">
                  <span className="px-2 py-1 bg-purple-100 rounded-full text-xs font-medium">
                    {amsha.theme_category}
                  </span>
                </div>
                <p className="text-sm text-gray-700">{amsha.theme_description}</p>
              </div>

              {/* Special Flags */}
              {amsha.special_flags && amsha.special_flags.length > 0 && (
                <div className="mb-3">
                  <div className="text-xs text-purple-600 mb-1 font-semibold">✨ Special Karmic Indicators</div>
                  <div className="flex flex-wrap gap-2">
                    {amsha.special_flags.map((flag, idx) => (
                      <span key={idx} className="px-3 py-1 bg-yellow-100 text-yellow-800 rounded-full text-xs font-bold">
                        {flag}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Positive Significations */}
              {amsha.positive_significations && amsha.positive_significations.length > 0 && (
                <div className="mb-2">
                  <div className="text-xs text-green-700 mb-1 font-semibold">✅ Positive Traits</div>
                  <div className="flex flex-wrap gap-2">
                    {amsha.positive_significations.map((sig, idx) => (
                      <span key={idx} className="px-2 py-1 bg-green-100 text-green-800 rounded text-xs">
                        {sig}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {/* Challenging Significations */}
              {amsha.challenging_significations && amsha.challenging_significations.length > 0 && (
                <div>
                  <div className="text-xs text-orange-700 mb-1 font-semibold">⚠️ Challenges to Overcome</div>
                  <div className="flex flex-wrap gap-2">
                    {amsha.challenging_significations.map((sig, idx) => (
                      <span key={idx} className="px-2 py-1 bg-orange-100 text-orange-800 rounded text-xs">
                        {sig}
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

function renderThemes(nadiData: NadiAnalysis) {
  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        Dominant Karmic Themes
      </h3>
      
      <div className="space-y-4">
        {nadiData.dominant_themes && nadiData.dominant_themes.length > 0 ? (
          nadiData.dominant_themes.map((theme, index) => (
            <div key={index} className="bg-gradient-to-r from-purple-50 to-indigo-50 rounded-lg p-5 border border-purple-200">
              <div className="flex items-start justify-between mb-3">
                <div>
                  <h4 className="text-lg font-bold text-purple-800">
                    #{index + 1}: {theme.theme_name}
                  </h4>
                  <p className="text-sm text-purple-600">Theme #{theme.theme_number}</p>
                </div>
                <div className="text-right">
                  <div className="text-sm text-purple-600">Planets</div>
                  <div className="text-2xl font-bold text-purple-800">{theme.planet_count}</div>
                </div>
              </div>

              <div className="mb-3">
                <div className="text-xs text-purple-600 mb-2 font-semibold">Category</div>
                <span className="px-3 py-1 bg-purple-200 text-purple-900 rounded-full text-sm font-medium">
                  {theme.category}
                </span>
              </div>

              <div>
                <div className="text-xs text-purple-600 mb-2 font-semibold">Planets Carrying This Theme</div>
                <div className="flex flex-wrap gap-2">
                  {theme.planets.map((planet, idx) => (
                    <span key={idx} className="px-3 py-1 bg-indigo-100 text-indigo-800 rounded-full text-sm font-bold">
                      {planet}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          ))
        ) : (
          <div className="text-gray-500 text-center p-8">
            No dominant themes detected
          </div>
        )}
      </div>
    </div>
  );
}

function renderPatterns(nadiData: NadiAnalysis) {
  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        Life Pattern Analysis
      </h3>

      {/* Spiritual Indicators */}
      {nadiData.spiritual_indicators && nadiData.spiritual_indicators.length > 0 && (
        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-5 border border-blue-200">
          <h4 className="font-bold text-blue-900 mb-3 flex items-center">
            <Sparkles className="w-5 h-5 mr-2 text-blue-600" />
            Spiritual Development Indicators
          </h4>
          <ul className="space-y-2">
            {nadiData.spiritual_indicators.map((indicator, idx) => (
              <li key={idx} className="flex items-start">
                <span className="text-blue-600 mr-2">✦</span>
                <span className="text-blue-800">{indicator}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Material Indicators */}
      {nadiData.material_indicators && nadiData.material_indicators.length > 0 && (
        <div className="bg-gradient-to-br from-green-50 to-emerald-50 rounded-lg p-5 border border-green-200">
          <h4 className="font-bold text-green-900 mb-3 flex items-center">
            <Star className="w-5 h-5 mr-2 text-green-600" />
            Material Success Indicators
          </h4>
          <ul className="space-y-2">
            {nadiData.material_indicators.map((indicator, idx) => (
              <li key={idx} className="flex items-start">
                <span className="text-green-600 mr-2">✦</span>
                <span className="text-green-800">{indicator}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Relationship Patterns */}
      {nadiData.relationship_patterns && nadiData.relationship_patterns.length > 0 && (
        <div className="bg-gradient-to-br from-pink-50 to-rose-50 rounded-lg p-5 border border-pink-200">
          <h4 className="font-bold text-pink-900 mb-3 flex items-center">
            <Heart className="w-5 h-5 mr-2 text-pink-600" />
            Relationship & Emotional Patterns
          </h4>
          <ul className="space-y-2">
            {nadiData.relationship_patterns.map((pattern, idx) => (
              <li key={idx} className="flex items-start">
                <span className="text-pink-600 mr-2">♥</span>
                <span className="text-pink-800">{pattern}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Special Amshas */}
      {nadiData.special_amshas_present && nadiData.special_amshas_present.length > 0 && (
        <div className="bg-gradient-to-br from-yellow-50 to-amber-50 rounded-lg p-5 border border-yellow-200">
          <h4 className="font-bold text-yellow-900 mb-3">✨ Special Karmic Amshas Present</h4>
          <div className="flex flex-wrap gap-3">
            {nadiData.special_amshas_present.map((amsha, idx) => (
              <span key={idx} className="px-4 py-2 bg-yellow-100 text-yellow-900 rounded-lg text-sm font-bold border border-yellow-300">
                {amsha}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

function renderInsights(nadiData: NadiAnalysis) {
  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold text-gray-900 mb-4">
        Nadi System Information
      </h3>

      {/* About Nadi System */}
      <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-lg p-6 border border-purple-200">
        <h4 className="font-bold text-purple-900 mb-3">About Nadi Astrology</h4>
        <div className="text-sm text-purple-800 space-y-3">
          <p>
            <strong>Nadi Astrology</strong> is an ancient system from Tamil Nadu, India, based on palm leaf manuscripts written by enlightened sages thousands of years ago.
          </p>
          <ul className="list-disc list-inside space-y-1 ml-2">
            <li><strong>150-Fold Division:</strong> Each zodiac degree is divided into 150 micro-divisions called amshas</li>
            <li><strong>1800 Themes:</strong> Total karmic patterns covering all aspects of human experience</li>
            <li><strong>Karmic Purpose:</strong> Reveals WHY certain events are destined, not just what or when</li>
            <li><strong>Soul Level:</strong> Provides insights into past life karma and spiritual evolution</li>
            <li><strong>Ancient Wisdom:</strong> Based on manuscripts that predate modern astrology by millennia</li>
          </ul>
        </div>
      </div>

      {/* System Metadata */}
      <div className="bg-white rounded-lg p-6 border border-gray-200">
        <h4 className="font-bold text-gray-900 mb-4">Analysis Details</h4>
        <div className="grid grid-cols-2 gap-4 text-sm">
          <div>
            <div className="text-gray-500 mb-1">System</div>
            <div className="font-semibold text-gray-800">{nadiData.metadata.system}</div>
          </div>
          <div>
            <div className="text-gray-500 mb-1">Version</div>
            <div className="font-semibold text-gray-800">{nadiData.metadata.version}</div>
          </div>
          <div>
            <div className="text-gray-500 mb-1">Division Type</div>
            <div className="font-semibold text-gray-800">{nadiData.metadata.divisions}</div>
          </div>
          <div>
            <div className="text-gray-500 mb-1">Total Themes</div>
            <div className="font-semibold text-gray-800">{nadiData.metadata.themes}</div>
          </div>
        </div>
      </div>

      {/* Integration with Other Systems */}
      <div className="bg-blue-50 rounded-lg p-6 border border-blue-200">
        <h4 className="font-bold text-blue-900 mb-3">Integration with Vedic & KP</h4>
        <div className="text-sm text-blue-800 space-y-2">
          <p>
            <strong>Three-System Formula for Complete Analysis:</strong>
          </p>
          <ul className="list-disc list-inside space-y-1 ml-2">
            <li><strong>Vedic Astrology:</strong> Shows WHAT will happen (events and themes)</li>
            <li><strong>KP Astrology:</strong> Shows WHEN it will happen (precise timing)</li>
            <li><strong>Nadi Astrology:</strong> Shows WHY it's destined (karmic purpose)</li>
          </ul>
          <div className="mt-4 p-3 bg-blue-100 rounded border border-blue-300">
            <p className="font-semibold text-blue-900">
              Vedic (WHAT) + KP (WHEN) + Nadi (WHY) = 90%+ Prediction Accuracy
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default NadiAstrologyDisplay;
