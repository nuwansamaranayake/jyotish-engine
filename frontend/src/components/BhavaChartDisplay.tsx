/**
 * Bhava Chart Display Component
 * 
 * Displays Bhava (House) chart with strength analysis
 */

import React, { useState, useEffect } from 'react';
import { bhavaAPI } from '../services/api';

interface BhavaChartDisplayProps {
  ascendantDegree: number;
  planets: any[];
  chartId?: string;
}

const BhavaChartDisplay: React.FC<BhavaChartDisplayProps> = ({ 
  ascendantDegree, 
  planets,
  chartId 
}) => {
  const [bhavaData, setBhavaData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [houseSystem, setHouseSystem] = useState<'whole_sign' | 'equal_house'>('whole_sign');

  useEffect(() => {
    const fetchBhavaChart = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await bhavaAPI.calculate(ascendantDegree, planets, houseSystem, chartId);
        setBhavaData(data);
      } catch (err: any) {
        setError(err.userMessage || 'Failed to calculate Bhava chart');
        console.error('Bhava chart error:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchBhavaChart();
  }, [ascendantDegree, planets, houseSystem, chartId]);

  if (loading) {
    return (
      <div className="p-4 bg-white dark:bg-gray-800 rounded-lg shadow">
        <div className="animate-pulse">
          <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4"></div>
          <div className="space-y-3">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="h-20 bg-gray-200 dark:bg-gray-700 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="p-4 bg-red-50 dark:bg-red-900/20 rounded-lg">
        <p className="text-red-600 dark:text-red-400">❌ {error}</p>
      </div>
    );
  }

  if (!bhavaData) return null;

  const getStrengthColor = (level: string) => {
    switch (level) {
      case 'Very Strong':
        return 'text-green-600 dark:text-green-400 bg-green-50 dark:bg-green-900/20';
      case 'Strong':
        return 'text-blue-600 dark:text-blue-400 bg-blue-50 dark:bg-blue-900/20';
      case 'Moderate':
        return 'text-yellow-600 dark:text-yellow-400 bg-yellow-50 dark:bg-yellow-900/20';
      default:
        return 'text-gray-600 dark:text-gray-400 bg-gray-50 dark:bg-gray-900/20';
    }
  };

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-2xl font-bold text-gray-800 dark:text-white">
            🏠 Bhava Chart
          </h2>
          <select
            value={houseSystem}
            onChange={(e) => setHouseSystem(e.target.value as any)}
            className="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg 
                     bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
          >
            <option value="whole_sign">Whole Sign</option>
            <option value="equal_house">Equal House</option>
          </select>
        </div>

        <div className="text-sm text-gray-600 dark:text-gray-400 mb-4">
          <p>
            <strong>House System:</strong> {bhavaData.bhava_chart.house_system}
          </p>
          <p>
            <strong>Ascendant:</strong> {bhavaData.bhava_chart.ascendant_degree.toFixed(2)}°
          </p>
        </div>

        {/* Analysis Summary */}
        <div className="grid grid-cols-2 gap-4 mb-4">
          <div className="p-3 bg-blue-50 dark:bg-blue-900/20 rounded">
            <p className="text-sm text-gray-600 dark:text-gray-400">Strongest Houses</p>
            <p className="text-lg font-semibold text-blue-600 dark:text-blue-400">
              {bhavaData.bhava_chart.strongest_houses.length > 0 
                ? bhavaData.bhava_chart.strongest_houses.join(', ')
                : 'None'}
            </p>
          </div>
          <div className="p-3 bg-gray-50 dark:bg-gray-900/20 rounded">
            <p className="text-sm text-gray-600 dark:text-gray-400">Empty Houses</p>
            <p className="text-lg font-semibold text-gray-600 dark:text-gray-400">
              {bhavaData.bhava_chart.empty_houses.length > 0
                ? bhavaData.bhava_chart.empty_houses.join(', ')
                : 'None'}
            </p>
          </div>
        </div>
      </div>

      {/* Houses Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {bhavaData.bhava_chart.houses.map((house: any) => (
          <div
            key={house.house_number}
            className="bg-white dark:bg-gray-800 rounded-lg shadow p-4"
          >
            <div className="flex justify-between items-start mb-3">
              <div>
                <h3 className="text-lg font-bold text-gray-800 dark:text-white">
                  House {house.house_number}
                </h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  {house.sign} ({house.lord})
                </p>
              </div>
              <div className="text-xs text-gray-500 dark:text-gray-400">
                <p>{house.cusp_degree.toFixed(1)}°</p>
                <p>Madhya: {house.bhava_madhya.toFixed(1)}°</p>
              </div>
            </div>

            {/* Planets in House */}
            {house.planets.length > 0 ? (
              <div className="space-y-2">
                {house.planets.map((planet: any, idx: number) => (
                  <div
                    key={idx}
                    className={`p-2 rounded ${getStrengthColor(planet.strength_level)}`}
                  >
                    <div className="flex justify-between items-center">
                      <span className="font-semibold">
                        {planet.planet}
                        {planet.retrograde && ' ℞'}
                      </span>
                      <span className="text-xs">{planet.strength_level}</span>
                    </div>
                    <div className="text-xs mt-1">
                      <p>Position: {planet.degree.toFixed(2)}°</p>
                      <p>From Madhya: {planet.distance_from_madhya.toFixed(2)}°</p>
                      <div className="mt-1 bg-gray-200 dark:bg-gray-700 rounded h-1">
                        <div
                          className="h-1 rounded bg-current"
                          style={{ width: `${planet.bhava_strength}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-gray-500 dark:text-gray-400 italic">
                Empty house
              </p>
            )}

            {/* House Significations */}
            <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
              <p className="text-xs text-gray-600 dark:text-gray-400 font-semibold mb-1">
                Significations:
              </p>
              <p className="text-xs text-gray-500 dark:text-gray-500">
                {house.significations.slice(0, 3).join(', ')}
              </p>
            </div>
          </div>
        ))}
      </div>

      {/* Comparison with Rashi */}
      {bhavaData.comparison_with_rashi?.has_differences && (
        <div className="bg-yellow-50 dark:bg-yellow-900/20 rounded-lg shadow p-4">
          <h3 className="text-lg font-semibold text-yellow-800 dark:text-yellow-400 mb-2">
            ⚠️ Differences from Rashi Chart
          </h3>
          <p className="text-sm text-gray-700 dark:text-gray-300 mb-3">
            {bhavaData.comparison_with_rashi.interpretation}
          </p>
          <div className="space-y-2">
            {bhavaData.comparison_with_rashi.differences.map((diff: any, idx: number) => (
              <div key={idx} className="text-sm">
                <p className="font-semibold">{diff.planet}:</p>
                <p className="text-gray-600 dark:text-gray-400">
                  Rashi House {diff.rashi_house} → Bhava House {diff.bhava_house}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default BhavaChartDisplay;
