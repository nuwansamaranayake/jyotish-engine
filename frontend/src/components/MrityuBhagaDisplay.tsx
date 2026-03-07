/**
 * Mrityu Bhaga Display Component
 * 
 * Displays Mrityu Bhaga (Degree of Death) analysis
 */

import React, { useState, useEffect } from 'react';
import { mrityuBhagaAPI } from '../services/api';

interface MrityuBhagaDisplayProps {
  planets: any[];
  chartId?: string;
}

const MrityuBhagaDisplay: React.FC<MrityuBhagaDisplayProps> = ({ planets, chartId }) => {
  const [mrityuData, setMrityuData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [orb, setOrb] = useState<number>(1.0);

  useEffect(() => {
    const fetchMrityuBhaga = async () => {
      try {
        setLoading(true);
        setError(null);
        const data = await mrityuBhagaAPI.analyze(planets, orb, chartId);
        setMrityuData(data);
      } catch (err: any) {
        setError(err.userMessage || 'Failed to analyze Mrityu Bhaga');
        console.error('Mrityu Bhaga error:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchMrityuBhaga();
  }, [planets, orb, chartId]);

  if (loading) {
    return (
      <div className="p-4 bg-white dark:bg-gray-800 rounded-lg shadow">
        <div className="animate-pulse">
          <div className="h-6 bg-gray-200 dark:bg-gray-700 rounded w-1/3 mb-4"></div>
          <div className="space-y-3">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-16 bg-gray-200 dark:bg-gray-700 rounded"></div>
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

  if (!mrityuData) return null;

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical':
        return 'bg-red-100 dark:bg-red-900/30 border-red-500 text-red-800 dark:text-red-300';
      case 'high':
        return 'bg-orange-100 dark:bg-orange-900/30 border-orange-500 text-orange-800 dark:text-orange-300';
      case 'medium':
        return 'bg-yellow-100 dark:bg-yellow-900/30 border-yellow-500 text-yellow-800 dark:text-yellow-300';
      case 'low':
        return 'bg-blue-100 dark:bg-blue-900/30 border-blue-500 text-blue-800 dark:text-blue-300';
      default:
        return 'bg-green-100 dark:bg-green-900/30 border-green-500 text-green-800 dark:text-green-300';
    }
  };

  const getSeverityIcon = (severity: string) => {
    switch (severity) {
      case 'critical':
        return '🚨';
      case 'high':
        return '⚠️';
      case 'medium':
        return '⚡';
      case 'low':
        return 'ℹ️';
      default:
        return '✅';
    }
  };

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-2xl font-bold text-gray-800 dark:text-white">
            ☠️ Mrityu Bhaga Analysis
          </h2>
          <div className="flex items-center gap-2">
            <label className="text-sm text-gray-600 dark:text-gray-400">
              Orb (degrees):
            </label>
            <select
              value={orb}
              onChange={(e) => setOrb(Number(e.target.value))}
              className="px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg 
                       bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            >
              <option value="0.5">0.5° (Exact)</option>
              <option value="1.0">1.0° (Standard)</option>
              <option value="2.0">2.0° (Broad)</option>
              <option value="3.0">3.0° (Very Broad)</option>
            </select>
          </div>
        </div>

        {/* Overall Summary */}
        <div className={`p-4 rounded-lg border-2 ${getSeverityColor(mrityuData.overall_severity)}`}>
          <div className="flex items-start gap-3">
            <span className="text-3xl">{getSeverityIcon(mrityuData.overall_severity)}</span>
            <div className="flex-1">
              <h3 className="font-bold text-lg mb-1">
                Overall Severity: {mrityuData.overall_severity.toUpperCase()}
              </h3>
              <p className="text-sm mb-2">
                {mrityuData.count === 0 
                  ? '✅ No planets on Mrityu Bhaga - Chart is favorable'
                  : `${mrityuData.count} planet${mrityuData.count > 1 ? 's' : ''} affected by Mrityu Bhaga`
                }
              </p>
              <p className="text-sm font-medium">{mrityuData.timing_guidance}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Affected Planets */}
      {mrityuData.affected_planets.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4">
          <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">
            Affected Planets
          </h3>
          <div className="space-y-3">
            {mrityuData.affected_planets.map((planet: any, idx: number) => (
              <div
                key={idx}
                className={`p-4 rounded-lg border-l-4 ${getSeverityColor(planet.severity)}`}
              >
                <div className="flex justify-between items-start mb-2">
                  <div>
                    <h4 className="font-bold text-lg">
                      {getSeverityIcon(planet.severity)} {planet.planet}
                    </h4>
                    <p className="text-sm">
                      {planet.sign} • {planet.proximity.toUpperCase()}
                    </p>
                  </div>
                  <span className="px-2 py-1 rounded text-xs font-semibold">
                    {planet.severity.toUpperCase()}
                  </span>
                </div>
                <p className="text-sm mb-3">{planet.interpretation}</p>
                
                {/* Remedies */}
                {planet.remedies && planet.remedies.length > 0 && (
                  <div className="mt-3 pt-3 border-t border-current/20">
                    <p className="text-xs font-semibold mb-2">Remedial Measures:</p>
                    <ul className="text-xs space-y-1">
                      {planet.remedies.slice(0, 3).map((remedy: string, ridx: number) => (
                        <li key={ridx} className="flex items-start gap-2">
                          <span>•</span>
                          <span>{remedy}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Caution Areas */}
      {mrityuData.caution_areas.length > 0 && (
        <div className="bg-yellow-50 dark:bg-yellow-900/20 rounded-lg shadow p-4">
          <h3 className="text-lg font-semibold text-yellow-800 dark:text-yellow-400 mb-3">
            ⚠️ Areas Requiring Caution
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            {mrityuData.caution_areas.map((area: string, idx: number) => (
              <div
                key={idx}
                className="p-2 bg-white dark:bg-gray-800 rounded text-sm"
              >
                {area}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Remedial Measures */}
      {mrityuData.remedial_measures.length > 0 && (
        <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg shadow p-4">
          <h3 className="text-lg font-semibold text-blue-800 dark:text-blue-400 mb-3">
            🕉️ General Remedial Measures
          </h3>
          <ul className="space-y-2">
            {mrityuData.remedial_measures.map((measure: string, idx: number) => (
              <li key={idx} className="flex items-start gap-2 text-sm text-gray-700 dark:text-gray-300">
                <span className="text-blue-600 dark:text-blue-400">✓</span>
                <span dangerouslySetInnerHTML={{ __html: measure.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') }} />
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* All Planets Table */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4">
        <h3 className="text-xl font-bold text-gray-800 dark:text-white mb-4">
          All Planet Positions
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b border-gray-200 dark:border-gray-700">
                <th className="text-left py-2 px-3">Planet</th>
                <th className="text-left py-2 px-3">Sign</th>
                <th className="text-right py-2 px-3">Degree</th>
                <th className="text-right py-2 px-3">Mrityu Bhaga</th>
                <th className="text-right py-2 px-3">Distance</th>
                <th className="text-center py-2 px-3">Status</th>
              </tr>
            </thead>
            <tbody>
              {Object.entries(mrityuData.all_planets).map(([planetName, data]: [string, any]) => (
                <tr
                  key={planetName}
                  className={`border-b border-gray-100 dark:border-gray-700 ${
                    data.is_on_mrityu_bhaga ? 'bg-red-50 dark:bg-red-900/10' : ''
                  }`}
                >
                  <td className="py-2 px-3 font-semibold">{data.planet}</td>
                  <td className="py-2 px-3">{data.sign}</td>
                  <td className="py-2 px-3 text-right">{data.planet_degree_in_sign.toFixed(2)}°</td>
                  <td className="py-2 px-3 text-right">{data.mrityu_bhaga_degree.toFixed(2)}°</td>
                  <td className="py-2 px-3 text-right">{data.distance.toFixed(2)}°</td>
                  <td className="py-2 px-3 text-center">
                    {data.is_on_mrityu_bhaga ? (
                      <span className="text-red-600 dark:text-red-400 font-semibold">⚠️ ON</span>
                    ) : (
                      <span className="text-green-600 dark:text-green-400">✓ Safe</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Info Box */}
      <div className="bg-gray-50 dark:bg-gray-900/50 rounded-lg p-4 text-sm text-gray-600 dark:text-gray-400">
        <p className="font-semibold mb-2">ℹ️ About Mrityu Bhaga</p>
        <p>
          Mrityu Bhaga refers to specific degrees in each zodiac sign that are considered 
          inauspicious in Vedic astrology. These are not literal "death degrees" but represent 
          vulnerable points requiring extra caution. Traditional remedies and careful timing 
          can help mitigate challenging effects.
        </p>
      </div>
    </div>
  );
};

export default MrityuBhagaDisplay;
