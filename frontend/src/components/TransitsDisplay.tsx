import React, { useState } from 'react';
import { Activity, TrendingUp, Home, Calendar, Zap, ArrowRight, Clock, AlertCircle, FastForward, Star } from 'lucide-react';
import {
  getTransitPlanetName,
  getTransitSignName,
  getTransitNakshatraName,
  getTransitNakshatraPada,
  formatDegrees,
  getPlanetSymbol,
  getSignSymbol,
} from '../utils/transitHelpers';
import type { TransitPlanetData } from '../utils/transitHelpers';

// Using TransitPlanetData type from helpers for backward compatibility
type TransitPlanetPosition = TransitPlanetData;

interface TransitAspect {
  transiting_planet: string;
  natal_planet: string;
  aspect_type: string;
  aspect_degree: number;
  orb: number;
  is_applying: boolean;
  strength: string;
  effect: string;
  interpretation: string;
}

interface TransitHouseAnalysis {
  planet: string;
  house: number;
  house_meaning: string;
  effect: string;
  duration: string;
  advice: string;
}

interface TransitsData {
  analysis_date: string;
  analysis_time: string;
  planetary_positions: TransitPlanetPosition[];
  aspects_to_natal: TransitAspect[];
  house_transits: TransitHouseAnalysis[];
  overall_energy: string;
  key_themes: string[];
  recommendations: string[];
}

interface SignChangeEvent {
  date: string;
  event_type: string;
  planet: string;
  from_sign: string;
  to_sign: string;
  significance: string;
}

interface FutureTransitsData {
  forecast_period: {
    start: string;
    end: string;
  };
  sign_changes: SignChangeEvent[];
  major_aspects: any[];
  retrograde_periods: any[];
  most_significant_dates: { date: string; significance: string }[];
  monthly_themes: { [key: string]: string[] };
}

interface TransitsDisplayProps {
  transitsData: TransitsData;
  futureTransitsData?: FutureTransitsData;
}

const TransitsDisplay: React.FC<TransitsDisplayProps> = ({ transitsData, futureTransitsData }) => {
  const [activeTab, setActiveTab] = useState<'positions' | 'aspects' | 'houses' | 'future'>('positions');

  // Helper functions imported from transitHelpers for getPlanetSymbol and getSignSymbol
  
  const getEnergyColor = (energy: string): string => {
    const colors: { [key: string]: string } = {
      'positive': 'bg-green-500',
      'balanced': 'bg-blue-500',
      'challenging': 'bg-orange-500'
    };
    return colors[energy] || 'bg-gray-500';
  };

  const getEffectColor = (effect: string): string => {
    const colors: { [key: string]: string } = {
      'positive': 'text-green-600 bg-green-50 border-green-200',
      'neutral': 'text-blue-600 bg-blue-50 border-blue-200',
      'challenging': 'text-orange-600 bg-orange-50 border-orange-200'
    };
    return colors[effect] || 'text-gray-600 bg-gray-50 border-gray-200';
  };

  const getStrengthBadgeColor = (strength: string): string => {
    const colors: { [key: string]: string } = {
      'very_strong': 'bg-purple-600 text-white',
      'strong': 'bg-purple-500 text-white',
      'moderate': 'bg-blue-500 text-white',
      'weak': 'bg-gray-400 text-white'
    };
    return colors[strength] || 'bg-gray-400 text-white';
  };

  // formatDegrees is now imported from transitHelpers

  const renderPlanetaryPositions = () => {
    return (
      <div className="space-y-6">
        {/* Current Transit Date */}
        <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg p-6 border border-indigo-200">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-indigo-600 rounded-lg">
              <Calendar className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-gray-800 mb-2">
                Current Transits - {transitsData.analysis_date}
              </h3>
              <p className="text-gray-700">
                Analysis Time: {transitsData.analysis_time} | Overall Energy:{' '}
                <span className={`px-3 py-1 rounded-full text-white ${getEnergyColor(transitsData.overall_energy)}`}>
                  {transitsData.overall_energy.toUpperCase()}
                </span>
              </p>
            </div>
          </div>
        </div>

        {/* Planetary Positions Table */}
        <div className="bg-white rounded-lg shadow-xl overflow-hidden">
          <div className="bg-indigo-600 p-4">
            <h4 className="font-bold text-white text-center text-lg">Transiting Planetary Positions</h4>
          </div>
          <div className="overflow-x-auto p-6">
            <table className="w-full border-collapse" style={{ border: '2px solid #4f46e5' }}>
              <thead>
                <tr style={{ backgroundColor: '#6366f1' }}>
                  <th className="p-3 text-left font-semibold text-white border border-indigo-600">Planet</th>
                  <th className="p-3 text-center font-semibold text-white border border-indigo-600">Sign</th>
                  <th className="p-3 text-center font-semibold text-white border border-indigo-600">Degrees</th>
                  <th className="p-3 text-left font-semibold text-white border border-indigo-600">Nakshatra</th>
                  <th className="p-3 text-center font-semibold text-white border border-indigo-600">House</th>
                  <th className="p-3 text-center font-semibold text-white border border-indigo-600">Status</th>
                </tr>
              </thead>
              <tbody>
                {transitsData.planetary_positions
                  .sort((a, b) => {
                    const order = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'];
                    return order.indexOf(getTransitPlanetName(a)) - order.indexOf(getTransitPlanetName(b));
                  })
                  .map((planet, index) => {
                    const planetName = getTransitPlanetName(planet);
                    const signName = getTransitSignName(planet);
                    const nakshatraName = getTransitNakshatraName(planet);
                    const pada = getTransitNakshatraPada(planet);
                    
                    return (
                    <tr key={index} className="hover:bg-gray-50 transition-colors">
                      <td className="p-3 border border-gray-300">
                        <div className="flex items-center gap-2">
                          <span className="text-2xl">{getPlanetSymbol(planetName)}</span>
                          <span className="font-semibold">{planetName}</span>
                        </div>
                      </td>
                      <td className="p-3 border border-gray-300 text-center">
                        <div className="flex items-center justify-center gap-2">
                          <span className="text-xl">{getSignSymbol(signName)}</span>
                          <span className="font-medium">{signName}</span>
                        </div>
                      </td>
                      <td className="p-3 border border-gray-300 text-center font-mono font-semibold">
                        {formatDegrees(planet.degrees_in_sign)}
                      </td>
                      <td className="p-3 border border-gray-300">
                        <span className="font-medium">{nakshatraName}</span>
                        <span className="text-sm text-gray-600"> (Pada {pada})</span>
                      </td>
                      <td className="p-3 border border-gray-300 text-center">
                        <span className="px-3 py-1 rounded-full font-semibold bg-indigo-100 text-indigo-800">
                          {planet.house_from_natal_ascendant}
                        </span>
                      </td>
                      <td className="p-3 border border-gray-300 text-center">
                        {planet.is_retrograde && (
                          <span className="px-2 py-1 rounded text-xs font-bold bg-red-100 text-red-700">
                            RETROGRADE
                          </span>
                        )}
                        {!planet.is_retrograde && (
                          <span className="px-2 py-1 rounded text-xs bg-green-100 text-green-700">
                            Direct
                          </span>
                        )}
                      </td>
                    </tr>
                  );
                  })}
              </tbody>
            </table>
          </div>
        </div>

        {/* Key Themes */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
          <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <Zap className="w-5 h-5 text-yellow-500" />
            Key Themes for This Period
          </h4>
          <div className="space-y-2">
            {transitsData.key_themes.map((theme, index) => (
              <div key={index} className="flex items-start gap-3 p-3 bg-yellow-50 rounded-lg border border-yellow-200">
                <ArrowRight className="w-5 h-5 text-yellow-600 flex-shrink-0 mt-0.5" />
                <p className="text-gray-700">{theme}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Recommendations */}
        <div className="bg-gradient-to-r from-blue-50 to-cyan-50 rounded-lg p-6 border border-blue-200">
          <h4 className="text-lg font-semibold text-blue-800 mb-4 flex items-center gap-2">
            <Activity className="w-5 h-5" />
            Guidance & Recommendations
          </h4>
          <div className="space-y-2">
            {transitsData.recommendations.map((rec, index) => (
              <div key={index} className="flex items-start gap-3 p-3 bg-white rounded-lg">
                <div className="w-6 h-6 rounded-full bg-blue-600 text-white flex items-center justify-center flex-shrink-0 text-sm font-bold">
                  {index + 1}
                </div>
                <p className="text-gray-700">{rec}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  };

  const renderAspects = () => {
    return (
      <div className="space-y-6">
        {/* Aspects Header */}
        <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg p-6 border border-purple-200">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-purple-600 rounded-lg">
              <TrendingUp className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-gray-800 mb-2">
                Transit-Natal Aspects
              </h3>
              <p className="text-gray-700">
                Active aspects between transiting planets and natal positions
              </p>
            </div>
          </div>
        </div>

        {/* Aspects Grid */}
        <div className="grid gap-4">
          {transitsData.aspects_to_natal.length === 0 ? (
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-8 text-center">
              <AlertCircle className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600">No significant aspects currently active</p>
            </div>
          ) : (
            transitsData.aspects_to_natal.map((aspect, index) => (
              <div
                key={index}
                className={`border-2 rounded-lg p-5 ${getEffectColor(aspect.effect)}`}
              >
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <span className="text-3xl">{getPlanetSymbol(aspect.transiting_planet)}</span>
                    <div>
                      <div className="font-bold text-lg">
                        {aspect.transiting_planet} {aspect.aspect_type} natal {aspect.natal_planet}
                      </div>
                      <div className="text-sm opacity-75">
                        {aspect.aspect_degree}° aspect | Orb: {aspect.orb.toFixed(2)}°
                      </div>
                    </div>
                  </div>
                  <div className="flex flex-col items-end gap-2">
                    <span className={`px-3 py-1 rounded-full text-xs font-bold ${getStrengthBadgeColor(aspect.strength)}`}>
                      {aspect.strength.replace('_', ' ').toUpperCase()}
                    </span>
                    {aspect.is_applying && (
                      <span className="px-2 py-1 rounded text-xs font-semibold bg-blue-600 text-white">
                        APPLYING
                      </span>
                    )}
                  </div>
                </div>
                <p className="text-sm font-medium mb-2">{aspect.interpretation}</p>
                <div className="flex items-center gap-2 text-xs">
                  <Clock className="w-4 h-4" />
                  <span>
                    {aspect.is_applying ? 'Getting closer - peak effect approaching' : 'Separating - effect waning'}
                  </span>
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    );
  };

  const renderFutureTransits = () => {
    if (!futureTransitsData) {
      return (
        <div className="space-y-6">
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
            <AlertCircle className="w-12 h-12 text-yellow-500 mx-auto mb-4" />
            <h3 className="text-yellow-800 font-semibold mb-2">Future Transit Data Not Loaded</h3>
            <p className="text-yellow-700">Loading major transits for the next 6 months...</p>
          </div>
        </div>
      );
    }

    return (
      <div className="space-y-6">
        {/* Future Transits Header */}
        <div className="bg-gradient-to-r from-purple-50 via-pink-50 to-orange-50 rounded-lg p-6 border border-purple-200">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-gradient-to-br from-purple-600 to-pink-600 rounded-lg">
              <FastForward className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-gray-800 mb-2">
                Major Transits - Next 6 Months
              </h3>
              <p className="text-gray-700">
                {futureTransitsData.forecast_period.start} to {futureTransitsData.forecast_period.end}
              </p>
            </div>
          </div>
        </div>

        {/* Sign Changes Section */}
        <div className="bg-white rounded-lg shadow-xl overflow-hidden">
          <div className="bg-gradient-to-r from-indigo-600 to-purple-600 p-4">
            <h4 className="font-bold text-white text-center text-lg flex items-center justify-center gap-2">
              <Star className="w-5 h-5" />
              Planetary Sign Changes
            </h4>
          </div>
          <div className="p-6">
            {futureTransitsData.sign_changes.length === 0 ? (
              <div className="text-center text-gray-500 py-8">
                <Calendar className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <p>No major sign changes in the next 6 months</p>
              </div>
            ) : (
              <div className="space-y-4">
                {futureTransitsData.sign_changes.map((event, index) => {
                  const isHighSignificance = event.significance === 'high';
                  return (
                    <div
                      key={index}
                      className={`border-2 rounded-lg p-5 transition-all hover:shadow-lg ${
                        isHighSignificance
                          ? 'border-purple-400 bg-gradient-to-r from-purple-50 to-pink-50'
                          : 'border-blue-300 bg-blue-50'
                      }`}
                    >
                      <div className="flex items-start justify-between mb-3">
                        <div className="flex items-center gap-3">
                          <span className="text-3xl">{getPlanetSymbol(event.planet)}</span>
                          <div>
                            <div className="font-bold text-lg text-gray-800">
                              {event.planet} enters {event.to_sign}
                            </div>
                            <div className="text-sm text-gray-600">
                              From {event.from_sign} on {event.date}
                            </div>
                          </div>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className="text-2xl">{getSignSymbol(event.to_sign)}</span>
                          {isHighSignificance && (
                            <span className="px-3 py-1 rounded-full text-xs font-bold bg-purple-600 text-white">
                              MAJOR
                            </span>
                          )}
                        </div>
                      </div>
                      <div className="flex items-center gap-2 text-sm text-gray-600">
                        <Calendar className="w-4 h-4" />
                        <span>
                          {isHighSignificance
                            ? 'Major transit - Long-term influence on this area of life'
                            : 'Notable transit - Medium-term influence'}
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        </div>

        {/* Most Significant Dates */}
        {futureTransitsData.most_significant_dates.length > 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
            <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
              <Zap className="w-5 h-5 text-yellow-500" />
              Key Dates to Watch
            </h4>
            <div className="space-y-3">
              {futureTransitsData.most_significant_dates.slice(0, 10).map((dateInfo, index) => (
                <div
                  key={index}
                  className="flex items-start gap-3 p-4 bg-gradient-to-r from-yellow-50 to-orange-50 rounded-lg border border-yellow-200"
                >
                  <div className="flex-shrink-0">
                    <div className="w-12 h-12 rounded-full bg-yellow-600 text-white flex items-center justify-center text-sm font-bold">
                      {new Date(dateInfo.date).getDate()}
                      <span className="text-xs ml-0.5">
                        {new Date(dateInfo.date).toLocaleDateString('en', { month: 'short' })}
                      </span>
                    </div>
                  </div>
                  <div className="flex-1">
                    <div className="font-semibold text-gray-800">{dateInfo.date}</div>
                    <div className="text-sm text-gray-700 mt-1">{dateInfo.significance}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Monthly Themes */}
        <div className="bg-gradient-to-r from-blue-50 to-cyan-50 rounded-lg p-6 border border-blue-200">
          <h4 className="text-lg font-semibold text-blue-800 mb-4 flex items-center gap-2">
            <TrendingUp className="w-5 h-5" />
            Monthly Overview
          </h4>
          <div className="space-y-4">
            {Object.entries(futureTransitsData.monthly_themes).map(([month, themes]) => (
              <div key={month} className="bg-white rounded-lg p-4">
                <div className="font-bold text-gray-800 mb-2">
                  {new Date(month + '-01').toLocaleDateString('en', { month: 'long', year: 'numeric' })}
                </div>
                <div className="space-y-1">
                  {themes.slice(0, 3).map((theme, idx) => (
                    <div key={idx} className="flex items-start gap-2 text-sm text-gray-700">
                      <ArrowRight className="w-4 h-4 text-blue-600 flex-shrink-0 mt-0.5" />
                      <span>{theme}</span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  };

  const renderHouseTransits = () => {
    return (
      <div className="space-y-6">
        {/* House Transits Header */}
        <div className="bg-gradient-to-r from-green-50 to-teal-50 rounded-lg p-6 border border-green-200">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-green-600 rounded-lg">
              <Home className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-gray-800 mb-2">
                House Transits
              </h3>
              <p className="text-gray-700">
                Planets transiting through your natal houses
              </p>
            </div>
          </div>
        </div>

        {/* House Transits Grid */}
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {transitsData.house_transits.map((transit, index) => (
            <div
              key={index}
              className="bg-white border-2 border-gray-200 rounded-lg p-5 hover:shadow-lg transition-shadow"
            >
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center gap-2">
                  <span className="text-2xl">{getPlanetSymbol(transit.planet)}</span>
                  <span className="font-bold text-lg">{transit.planet}</span>
                </div>
                <span className="px-3 py-1 rounded-full font-bold bg-green-100 text-green-800">
                  House {transit.house}
                </span>
              </div>
              
              <div className="space-y-3">
                <div>
                  <div className="text-xs font-semibold text-gray-500 uppercase mb-1">House Meaning</div>
                  <div className="text-sm text-gray-700">{transit.house_meaning}</div>
                </div>
                
                <div>
                  <div className="text-xs font-semibold text-gray-500 uppercase mb-1">Effect</div>
                  <div className="text-sm text-gray-800 font-medium">{transit.effect}</div>
                </div>
                
                <div>
                  <div className="text-xs font-semibold text-gray-500 uppercase mb-1">Duration</div>
                  <div className="text-sm text-gray-600">{transit.duration}</div>
                </div>
                
                <div className="pt-3 border-t border-gray-200">
                  <div className="text-xs font-semibold text-blue-600 uppercase mb-1">Advice</div>
                  <div className="text-sm text-blue-800">{transit.advice}</div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  return (
    <div className="w-full space-y-6">
      {/* Tab Navigation */}
      <div className="bg-white rounded-lg shadow-md border border-gray-200">
        <div className="flex border-b border-gray-200">
          <button
            onClick={() => setActiveTab('positions')}
            className={`flex-1 px-4 py-4 font-semibold transition-colors ${
              activeTab === 'positions'
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <Activity className="w-5 h-5" />
              <span className="hidden sm:inline">Current </span>
              <span>Positions</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('aspects')}
            className={`flex-1 px-4 py-4 font-semibold transition-colors ${
              activeTab === 'aspects'
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <TrendingUp className="w-5 h-5" />
              <span className="hidden sm:inline">Transit </span>
              <span>Aspects</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('houses')}
            className={`flex-1 px-4 py-4 font-semibold transition-colors ${
              activeTab === 'houses'
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <Home className="w-5 h-5" />
              <span className="hidden sm:inline">House </span>
              <span>Transits</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('future')}
            className={`flex-1 px-4 py-4 font-semibold transition-colors ${
              activeTab === 'future'
                ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <FastForward className="w-5 h-5" />
              <span className="hidden sm:inline">Next </span>
              <span>6 Months</span>
            </div>
          </button>
        </div>
      </div>

      {/* Tab Content */}
      <div>
        {activeTab === 'positions' && renderPlanetaryPositions()}
        {activeTab === 'aspects' && renderAspects()}
        {activeTab === 'houses' && renderHouseTransits()}
        {activeTab === 'future' && renderFutureTransits()}
      </div>
    </div>
  );
};

export default TransitsDisplay;
