import React, { useState } from 'react';
import { ChevronDown, ChevronRight, Info } from 'lucide-react';
import { getPlanetName } from '../../utils/planetHelpers';

interface ShadbalaBreakdown {
  sthana_bala: number;
  dig_bala: number;
  kala_bala: number;
  chesta_bala: number;
  naisargika_bala: number;
  drik_bala: number;
}

interface PlanetStrength {
  planet: string;  // Deprecated field (backward compat)
  name?: string;   // New field (v1.0)
  total_strength: number;
  required_strength: number;
  strength_ratio: number;
  breakdown: ShadbalaBreakdown;
  strength_level: string;
  interpretation: string;
}

interface ShadbalaDisplayProps {
  planets: PlanetStrength[];
}

const getStrengthColor = (strengthLevel: string): string => {
  const colorMap: { [key: string]: string } = {
    'Extremely Strong': 'bg-green-600 text-white',
    'Very Strong': 'bg-green-500 text-white',
    'Strong': 'bg-green-400 text-white',
    'Moderate': 'bg-yellow-500 text-white',
    'Weak': 'bg-orange-500 text-white',
    'Very Weak': 'bg-red-500 text-white',
  };
  return colorMap[strengthLevel] || 'bg-gray-500 text-white';
};

const getRatioBarColor = (ratio: number): string => {
  if (ratio >= 1.5) return 'bg-green-600';
  if (ratio >= 1.2) return 'bg-green-500';
  if (ratio >= 1.0) return 'bg-green-400';
  if (ratio >= 0.8) return 'bg-yellow-500';
  if (ratio >= 0.6) return 'bg-orange-500';
  return 'bg-red-500';
};

const breakdownLabels: { [key: string]: string } = {
  sthana_bala: 'Positional Strength',
  dig_bala: 'Directional Strength',
  kala_bala: 'Temporal Strength',
  chesta_bala: 'Motional Strength',
  naisargika_bala: 'Natural Strength',
  drik_bala: 'Aspectual Strength',
};

export const ShadbalaDisplay: React.FC<ShadbalaDisplayProps> = ({ planets }) => {
  const [expandedPlanets, setExpandedPlanets] = useState<Set<string>>(new Set());

  const togglePlanet = (planet: string) => {
    const newExpanded = new Set(expandedPlanets);
    if (newExpanded.has(planet)) {
      newExpanded.delete(planet);
    } else {
      newExpanded.add(planet);
    }
    setExpandedPlanets(newExpanded);
  };

  // Helper to get planet name (backward compatible)
  const getPlanetDisplayName = (planet: PlanetStrength): string => {
    return planet.name || planet.planet || 'Unknown';
  };

  return (
    <div className="grid gap-4">
      {planets.map((planet) => {
        const planetName = getPlanetDisplayName(planet);
        return (
        <div key={planetName} className="border rounded-lg overflow-hidden">
          {/* Planet Header */}
          <div
            className="p-4 bg-gradient-to-r from-blue-50 to-purple-50 cursor-pointer hover:from-blue-100 hover:to-purple-100 transition-colors"
            onClick={() => togglePlanet(planetName)}
          >
            <div className="flex justify-between items-center mb-2">
              <div className="flex items-center gap-2">
                {expandedPlanets.has(planetName) ? (
                  <ChevronDown className="w-4 h-4" />
                ) : (
                  <ChevronRight className="w-4 h-4" />
                )}
                <h3 className="font-semibold text-lg">{planetName}</h3>
              </div>
              <span
                className={`px-3 py-1 rounded-full text-xs font-medium ${getStrengthColor(
                  planet.strength_level
                )}`}
              >
                {planet.strength_level}
              </span>
            </div>

            {/* Strength Bar */}
            <div className="space-y-2">
              <div className="flex justify-between items-center text-sm">
                <span className="text-gray-600">Strength Ratio</span>
                <span className="font-semibold">
                  {planet.strength_ratio.toFixed(2)} ({planet.total_strength.toFixed(2)} / {planet.required_strength.toFixed(2)} Rupas)
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
                <div
                  className={`h-full ${getRatioBarColor(planet.strength_ratio)} transition-all duration-500`}
                  style={{ width: `${Math.min(planet.strength_ratio * 100, 100)}%` }}
                />
              </div>
            </div>

            {/* Interpretation */}
            <p className="text-sm text-gray-700 mt-3">{planet.interpretation}</p>
          </div>

          {/* Expanded Breakdown */}
          {expandedPlanets.has(planetName) && (
            <div className="p-4 bg-white border-t">
              <h4 className="font-semibold text-sm mb-3 flex items-center gap-2">
                <Info className="w-4 h-4" />
                Strength Components (Shadbala)
              </h4>
              <div className="grid gap-3">
                {Object.entries(planet.breakdown).map(([key, value]) => {
                  const maxValue = Math.max(...Object.values(planet.breakdown));
                  const percentage = maxValue > 0 ? (value / maxValue) * 100 : 0;
                  
                  return (
                    <div key={key} className="space-y-1">
                      <div className="flex justify-between items-center text-xs">
                        <span className="text-gray-700">{breakdownLabels[key]}</span>
                        <span className="font-semibold">{value.toFixed(2)} Rupas</span>
                      </div>
                      <div className="w-full bg-gray-100 rounded-full h-2 overflow-hidden">
                        <div
                          className="h-full bg-blue-500 transition-all duration-300"
                          style={{ width: `${percentage}%` }}
                        />
                      </div>
                    </div>
                  );
                })}
              </div>

              {/* Total Display */}
              <div className="mt-4 pt-4 border-t border-gray-200">
                <div className="flex justify-between items-center">
                  <span className="font-semibold text-sm">Total Strength</span>
                  <span className="font-bold text-lg text-blue-600">
                    {planet.total_strength.toFixed(2)} Rupas
                  </span>
                </div>
              </div>
            </div>
          )}
        </div>
      );
      })}
    </div>
  );
};

export default ShadbalaDisplay;
