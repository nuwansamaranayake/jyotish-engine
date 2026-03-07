import React, { useState } from 'react';
import { BarChart3, TrendingUp, Info, Star, Home, Activity } from 'lucide-react';

interface HouseScore {
  house: number;
  score: number;
  strength: string;
  interpretation: string;
}

interface BhinnaAshtakavarga {
  planet: string;
  house_scores: { [key: number]: number };
  total_bindus: number;
  planet_house: number;
  standard_bindus: number;
  percentage: number;
  strength_level: string;
}

interface SarvashtakavargaData {
  house_scores: { [key: number]: number };
  total_bindus: number;
  house_interpretations: { [key: number]: any };
}

interface StrongestHouse {
  house: number;
  score: number;
  meaning: string;
}

interface WeakestHouse {
  house: number;
  score: number;
  meaning: string;
  recommendation: string;
}

interface PlanetaryStrength {
  planet: string;
  total_bindus: number;
  standard: number;
  percentage: number;
  strength: string;
}

interface AshtakavargaInterpretations {
  overall: string;
  strongest_houses: StrongestHouse[];
  weakest_houses: WeakestHouse[];
  planetary_strength: { [key: string]: PlanetaryStrength };
}

interface TransitScore {
  house: number;
  score: number;
  transit_result: string;
  recommendation: string;
}

interface AshtakavargaData {
  bhinna_ashtakavarga: { [key: string]: BhinnaAshtakavarga };
  sarvashtakavarga: SarvashtakavargaData;
  interpretations: AshtakavargaInterpretations;
  transit_scores: { [key: number]: TransitScore };
}

interface AshtakavargaDisplayProps {
  ashtakavarga: AshtakavargaData;
}

const AshtakavargaDisplay: React.FC<AshtakavargaDisplayProps> = ({ ashtakavarga }) => {
  const [activeTab, setActiveTab] = useState<'sarva' | 'bhinna' | 'transit'>('sarva');
  const [selectedPlanet, setSelectedPlanet] = useState<string>('Sun');

  const planets = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn'];
  
  const houseMeanings: { [key: number]: string } = {
    1: 'Self, personality, health, vitality',
    2: 'Wealth, family, speech, values',
    3: 'Siblings, courage, short journeys, communication',
    4: 'Mother, home, property, emotional foundation',
    5: 'Children, creativity, intelligence, past karma',
    6: 'Health, enemies, service, daily work',
    7: 'Spouse, partnerships, business, relationships',
    8: 'Longevity, transformation, inheritance, occult',
    9: 'Father, luck, dharma, higher learning, long journeys',
    10: 'Career, status, authority, public life',
    11: 'Gains, income, aspirations, elder siblings',
    12: 'Losses, expenses, spirituality, foreign lands'
  };

  const getStrengthColor = (strength: string): string => {
    const colors: { [key: string]: string } = {
      'Excellent': 'bg-green-500',
      'Very Good': 'bg-green-400',
      'Good': 'bg-blue-400',
      'Moderate': 'bg-yellow-400',
      'Weak': 'bg-orange-400',
      'Strong': 'bg-green-500',
    };
    return colors[strength] || 'bg-gray-400';
  };

  const getScoreColor = (score: number): string => {
    if (score >= 35) return 'text-green-600 font-bold';
    if (score >= 30) return 'text-green-500 font-semibold';
    if (score >= 25) return 'text-blue-500';
    if (score >= 20) return 'text-yellow-600';
    return 'text-orange-600';
  };

  const renderSarvashtakavarga = () => {
    const { sarvashtakavarga, interpretations } = ashtakavarga;
    
    return (
      <div className="space-y-6">
        {/* Overall Summary */}
        <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg p-6 border border-indigo-200">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-indigo-600 rounded-lg">
              <BarChart3 className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-gray-800 mb-2">
                Sarvashtakavarga - Combined House Strength
              </h3>
              <p className="text-gray-700 mb-3">{interpretations.overall}</p>
              <div className="flex items-center gap-4">
                <div className="px-4 py-2 bg-white rounded-lg shadow-sm">
                  <span className="text-sm text-gray-600">Total Bindus:</span>
                  <span className="ml-2 text-2xl font-bold text-indigo-600">
                    {sarvashtakavarga.total_bindus}
                  </span>
                </div>
                <div className="px-4 py-2 bg-white rounded-lg shadow-sm">
                  <span className="text-sm text-gray-600">Standard:</span>
                  <span className="ml-2 text-lg font-semibold text-gray-700">
                    ~337
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* House Scores Grid */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
          <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center gap-2">
            <Home className="w-5 h-5" />
            House-wise Scores
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {Array.from({ length: 12 }, (_, i) => i + 1).map(house => {
              const score = sarvashtakavarga.house_scores[house];
              const interp = sarvashtakavarga.house_interpretations[house];
              
              return (
                <div
                  key={house}
                  className="border border-gray-200 rounded-lg p-4 hover:shadow-lg transition-shadow"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-semibold text-gray-700">
                      House {house}
                    </span>
                    <span className={`text-2xl font-bold ${getScoreColor(score)}`}>
                      {score}
                    </span>
                  </div>
                  <div className="mb-3">
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className={`h-2 rounded-full ${getStrengthColor(interp?.strength || 'Moderate')}`}
                        style={{ width: `${(score / 40) * 100}%` }}
                      />
                    </div>
                  </div>
                  <p className="text-xs text-gray-600 mb-1">{houseMeanings[house]}</p>
                  <div className="mt-2">
                    <span className={`text-xs px-2 py-1 rounded-full ${getStrengthColor(interp?.strength || 'Moderate')} text-white`}>
                      {interp?.strength || 'Moderate'}
                    </span>
                  </div>
                  <p className="text-xs text-gray-500 mt-2">{interp?.interpretation}</p>
                </div>
              );
            })}
          </div>
        </div>

        {/* Strongest & Weakest Houses */}
        <div className="grid md:grid-cols-2 gap-6">
          {/* Strongest Houses */}
          <div className="bg-green-50 rounded-lg p-6 border border-green-200">
            <h4 className="text-lg font-semibold text-green-800 mb-4 flex items-center gap-2">
              <TrendingUp className="w-5 h-5" />
              Strongest Houses
            </h4>
            <div className="space-y-3">
              {interpretations.strongest_houses.map((house, idx) => (
                <div
                  key={idx}
                  className="bg-white rounded-lg p-4 shadow-sm"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-semibold text-gray-800">
                      House {house.house}
                    </span>
                    <span className="text-xl font-bold text-green-600">
                      {house.score} bindus
                    </span>
                  </div>
                  <p className="text-sm text-gray-600">{house.meaning}</p>
                </div>
              ))}
            </div>
          </div>

          {/* Weakest Houses */}
          <div className="bg-orange-50 rounded-lg p-6 border border-orange-200">
            <h4 className="text-lg font-semibold text-orange-800 mb-4 flex items-center gap-2">
              <Info className="w-5 h-5" />
              Areas Needing Attention
            </h4>
            <div className="space-y-3">
              {interpretations.weakest_houses.map((house, idx) => (
                <div
                  key={idx}
                  className="bg-white rounded-lg p-4 shadow-sm"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="font-semibold text-gray-800">
                      House {house.house}
                    </span>
                    <span className="text-xl font-bold text-orange-600">
                      {house.score} bindus
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mb-2">{house.meaning}</p>
                  <p className="text-xs text-orange-700 bg-orange-100 rounded px-2 py-1">
                    → {house.recommendation}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderBhinnaAshtakavarga = () => {
    const planetData = ashtakavarga.bhinna_ashtakavarga[selectedPlanet];
    if (!planetData) return null;

    const planetaryStrength = ashtakavarga.interpretations.planetary_strength[selectedPlanet];

    return (
      <div className="space-y-6">
        {/* Planet Selector */}
        <div className="bg-white rounded-lg shadow-md p-4 border border-gray-200">
          <h4 className="text-sm font-semibold text-gray-700 mb-3">Select Planet</h4>
          <div className="flex flex-wrap gap-2">
            {planets.map(planet => (
              <button
                key={planet}
                onClick={() => setSelectedPlanet(planet)}
                className={`px-4 py-2 rounded-lg font-medium transition-all ${
                  selectedPlanet === planet
                    ? 'bg-indigo-600 text-white shadow-lg scale-105'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                {planet}
              </button>
            ))}
          </div>
        </div>

        {/* Planet Summary */}
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg p-6 border border-blue-200">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-blue-600 rounded-lg">
              <Star className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-gray-800 mb-2">
                {selectedPlanet} Ashtakavarga
              </h3>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
                <div className="bg-white rounded-lg p-3 shadow-sm">
                  <span className="text-xs text-gray-600">Total Bindus</span>
                  <p className="text-2xl font-bold text-blue-600">
                    {planetData.total_bindus}
                  </p>
                </div>
                <div className="bg-white rounded-lg p-3 shadow-sm">
                  <span className="text-xs text-gray-600">Standard</span>
                  <p className="text-2xl font-bold text-gray-700">
                    {planetData.standard_bindus}
                  </p>
                </div>
                <div className="bg-white rounded-lg p-3 shadow-sm">
                  <span className="text-xs text-gray-600">Percentage</span>
                  <p className="text-2xl font-bold text-indigo-600">
                    {planetData.percentage}%
                  </p>
                </div>
                <div className="bg-white rounded-lg p-3 shadow-sm">
                  <span className="text-xs text-gray-600">Strength</span>
                  <p className={`text-lg font-bold ${
                    planetData.strength_level === 'Strong' ? 'text-green-600' :
                    planetData.strength_level === 'Moderate' ? 'text-yellow-600' :
                    'text-orange-600'
                  }`}>
                    {planetData.strength_level}
                  </p>
                </div>
              </div>
              <p className="text-sm text-gray-600 mt-3">
                Planet placed in House {planetData.planet_house}
              </p>
            </div>
          </div>
        </div>

        {/* House Contributions */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
          <h4 className="text-lg font-semibold text-gray-800 mb-4">
            {selectedPlanet}'s Contribution to Each House
          </h4>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {Array.from({ length: 12 }, (_, i) => i + 1).map(house => {
              const score = planetData.house_scores[house];
              const maxScore = 8; // Maximum possible for Bhinna
              
              return (
                <div
                  key={house}
                  className="border border-gray-200 rounded-lg p-4 hover:shadow-lg transition-shadow"
                >
                  <div className="flex items-center justify-between mb-2">
                    <span className="text-sm font-semibold text-gray-700">
                      H{house}
                    </span>
                    <span className="text-xl font-bold text-indigo-600">
                      {score}
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 rounded-full h-2">
                    <div
                      className="h-2 rounded-full bg-indigo-600"
                      style={{ width: `${(score / maxScore) * 100}%` }}
                    />
                  </div>
                  <p className="text-xs text-gray-500 mt-2">
                    {houseMeanings[house]}
                  </p>
                </div>
              );
            })}
          </div>
        </div>

        {/* Planetary Strength Analysis */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
          <h4 className="text-lg font-semibold text-gray-800 mb-4">All Planets Strength Comparison</h4>
          <div className="space-y-3">
            {planets.map(planet => {
              const strength = ashtakavarga.interpretations.planetary_strength[planet];
              if (!strength) return null;
              
              const percentage = (strength.total_bindus / strength.standard) * 100;
              
              return (
                <div key={planet} className="flex items-center gap-4">
                  <div className="w-24 text-sm font-semibold text-gray-700">
                    {planet}
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <div className="flex-1 bg-gray-200 rounded-full h-3">
                        <div
                          className={`h-3 rounded-full ${
                            strength.strength === 'Strong' ? 'bg-green-500' :
                            strength.strength === 'Moderate' ? 'bg-yellow-500' :
                            'bg-orange-500'
                          }`}
                          style={{ width: `${Math.min(percentage, 100)}%` }}
                        />
                      </div>
                      <span className="text-sm font-semibold text-gray-700 w-16 text-right">
                        {strength.percentage}%
                      </span>
                    </div>
                    <div className="flex items-center gap-2 text-xs text-gray-600">
                      <span>{strength.total_bindus}/{strength.standard} bindus</span>
                      <span className={`px-2 py-0.5 rounded-full ${
                        strength.strength === 'Strong' ? 'bg-green-100 text-green-700' :
                        strength.strength === 'Moderate' ? 'bg-yellow-100 text-yellow-700' :
                        'bg-orange-100 text-orange-700'
                      }`}>
                        {strength.strength}
                      </span>
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    );
  };

  const renderTransitPredictions = () => {
    return (
      <div className="space-y-6">
        {/* Info Header */}
        <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg p-6 border border-purple-200">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-purple-600 rounded-lg">
              <Activity className="w-6 h-6 text-white" />
            </div>
            <div>
              <h3 className="text-xl font-bold text-gray-800 mb-2">
                Transit Predictions
              </h3>
              <p className="text-gray-700 mb-2">
                Use these scores to determine the best timing for activities in each life area.
              </p>
              <div className="flex flex-wrap gap-2 text-sm">
                <span className="px-3 py-1 bg-green-100 text-green-700 rounded-full">
                  28+ bindus = Favorable
                </span>
                <span className="px-3 py-1 bg-yellow-100 text-yellow-700 rounded-full">
                  22-27 bindus = Moderate
                </span>
                <span className="px-3 py-1 bg-orange-100 text-orange-700 rounded-full">
                  Below 22 = Challenging
                </span>
              </div>
            </div>
          </div>
        </div>

        {/* Transit Guidance by House */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {Array.from({ length: 12 }, (_, i) => i + 1).map(house => {
            const transit = ashtakavarga.transit_scores[house];
            if (!transit) return null;
            
            const resultColor = {
              'Favorable': 'border-green-300 bg-green-50',
              'Moderate': 'border-yellow-300 bg-yellow-50',
              'Challenging': 'border-orange-300 bg-orange-50'
            }[transit.transit_result] || 'border-gray-300 bg-gray-50';
            
            const iconColor = {
              'Favorable': 'text-green-600',
              'Moderate': 'text-yellow-600',
              'Challenging': 'text-orange-600'
            }[transit.transit_result] || 'text-gray-600';

            return (
              <div
                key={house}
                className={`border-2 rounded-lg p-5 ${resultColor} hover:shadow-lg transition-all`}
              >
                <div className="flex items-start justify-between mb-3">
                  <div>
                    <h4 className="text-lg font-bold text-gray-800">
                      House {house}
                    </h4>
                    <p className="text-sm text-gray-600">{houseMeanings[house]}</p>
                  </div>
                  <div className="text-right">
                    <div className={`text-2xl font-bold ${iconColor}`}>
                      {transit.score}
                    </div>
                    <div className="text-xs text-gray-500">bindus</div>
                  </div>
                </div>
                
                <div className={`inline-block px-3 py-1 rounded-full text-sm font-semibold mb-3 ${
                  transit.transit_result === 'Favorable' ? 'bg-green-200 text-green-800' :
                  transit.transit_result === 'Moderate' ? 'bg-yellow-200 text-yellow-800' :
                  'bg-orange-200 text-orange-800'
                }`}>
                  {transit.transit_result}
                </div>
                
                <p className="text-sm text-gray-700 bg-white rounded p-3 border border-gray-200">
                  → {transit.recommendation}
                </p>
              </div>
            );
          })}
        </div>

        {/* Usage Guide */}
        <div className="bg-blue-50 rounded-lg p-6 border border-blue-200">
          <h4 className="text-lg font-semibold text-blue-900 mb-3">
            How to Use Transit Predictions
          </h4>
          <ul className="space-y-2 text-sm text-blue-800">
            <li className="flex items-start gap-2">
              <span className="text-blue-600 font-bold">•</span>
              <span>When planets transit through houses with high scores (28+), it's an excellent time for activities related to that house</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-blue-600 font-bold">•</span>
              <span>Moderate scores (22-27) suggest proceeding with awareness and preparation</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-blue-600 font-bold">•</span>
              <span>Low scores (below 22) indicate challenges; consider delaying major initiatives if possible</span>
            </li>
            <li className="flex items-start gap-2">
              <span className="text-blue-600 font-bold">•</span>
              <span>Combine this with current Dasha periods for most accurate timing</span>
            </li>
          </ul>
        </div>
      </div>
    );
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg p-6 text-white shadow-lg">
        <h2 className="text-3xl font-bold mb-2">Ashtakavarga Analysis</h2>
        <p className="text-indigo-100">
          Predictive system showing benefic points (bindus) for each house and planet
        </p>
      </div>

      {/* Tabs */}
      <div className="bg-white rounded-lg shadow-md border border-gray-200 overflow-hidden">
        <div className="flex border-b border-gray-200">
          <button
            onClick={() => setActiveTab('sarva')}
            className={`flex-1 px-6 py-4 font-semibold transition-all ${
              activeTab === 'sarva'
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <Home className="w-5 h-5" />
              <span>Sarvashtakavarga</span>
            </div>
            <div className="text-xs mt-1 opacity-75">Combined House Scores</div>
          </button>
          <button
            onClick={() => setActiveTab('bhinna')}
            className={`flex-1 px-6 py-4 font-semibold transition-all ${
              activeTab === 'bhinna'
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <Star className="w-5 h-5" />
              <span>Bhinna Ashtakavarga</span>
            </div>
            <div className="text-xs mt-1 opacity-75">Individual Planets</div>
          </button>
          <button
            onClick={() => setActiveTab('transit')}
            className={`flex-1 px-6 py-4 font-semibold transition-all ${
              activeTab === 'transit'
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <Activity className="w-5 h-5" />
              <span>Transit Predictions</span>
            </div>
            <div className="text-xs mt-1 opacity-75">Timing Guidance</div>
          </button>
        </div>

        {/* Tab Content */}
        <div className="p-6">
          {activeTab === 'sarva' && renderSarvashtakavarga()}
          {activeTab === 'bhinna' && renderBhinnaAshtakavarga()}
          {activeTab === 'transit' && renderTransitPredictions()}
        </div>
      </div>

      {/* Information Footer */}
      <div className="bg-gray-50 rounded-lg p-6 border border-gray-200">
        <h4 className="font-semibold text-gray-800 mb-3 flex items-center gap-2">
          <Info className="w-5 h-5" />
          About Ashtakavarga
        </h4>
        <p className="text-sm text-gray-700 mb-2">
          Ashtakavarga is a highly accurate predictive method in Vedic astrology that assigns 
          benefic points (bindus) to each house based on planetary positions.
        </p>
        <div className="grid md:grid-cols-3 gap-4 mt-4">
          <div className="bg-white rounded p-3 border border-gray-200">
            <h5 className="font-semibold text-sm text-gray-800 mb-1">Sarvashtakavarga</h5>
            <p className="text-xs text-gray-600">
              Combined scores showing overall house strength. Standard total is ~337 bindus.
            </p>
          </div>
          <div className="bg-white rounded p-3 border border-gray-200">
            <h5 className="font-semibold text-sm text-gray-800 mb-1">Bhinna Ashtakavarga</h5>
            <p className="text-xs text-gray-600">
              Individual planet contributions. Each planet has standard expected bindus.
            </p>
          </div>
          <div className="bg-white rounded p-3 border border-gray-200">
            <h5 className="font-semibold text-sm text-gray-800 mb-1">Transit Scores</h5>
            <p className="text-xs text-gray-600">
              Timing guidance for activities. Higher scores indicate better support.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AshtakavargaDisplay;
