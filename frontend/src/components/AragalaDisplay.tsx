/**
 * Aragala Display Component
 * 
 * Displays Jaimini Aragala (Interventions/Obstructions) analysis
 * Shows Subha (benefic support) and Papa (malefic obstacles) with Virodha cancellations
 */

import React from 'react';

interface AragalaDisplayProps {
  aragalaData: any;
}

const AragalaDisplay: React.FC<AragalaDisplayProps> = ({ aragalaData }) => {
  if (!aragalaData) {
    return (
      <div className="p-4 bg-gray-50 dark:bg-gray-900/20 rounded-lg">
        <p className="text-gray-600 dark:text-gray-400">
          ℹ️ Aragala data not available
        </p>
      </div>
    );
  }

  const getStrengthColor = (strength: number, isSubha: boolean) => {
    if (strength === 0) return 'text-gray-500 dark:text-gray-400';
    
    if (isSubha) {
      if (strength > 50) return 'text-green-600 dark:text-green-400';
      if (strength > 20) return 'text-blue-600 dark:text-blue-400';
      return 'text-cyan-600 dark:text-cyan-400';
    } else {
      if (strength > 50) return 'text-red-600 dark:text-red-400';
      if (strength > 20) return 'text-orange-600 dark:text-orange-400';
      return 'text-yellow-600 dark:text-yellow-400';
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'subha':
        return '✅';
      case 'papa':
        return '⚠️';
      case 'mixed':
        return '⚖️';
      default:
        return '⚪';
    }
  };

  const getPositionLabel = (position: string) => {
    switch (position) {
      case 'primary':
        return '1st (Strongest)';
      case 'secondary':
        return '2nd (Moderate)';
      case 'tertiary':
        return '3rd (Weak)';
      default:
        return position;
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <h2 className="text-2xl font-bold text-gray-800 dark:text-white mb-2">
          🔗 Aragala Analysis
        </h2>
        <p className="text-sm text-gray-600 dark:text-gray-400 mb-4">
          Jaimini system showing interventions (Subha = support, Papa = obstacles) with Virodha cancellations
        </p>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
          {/* Strongest Support */}
          <div className="p-4 bg-green-50 dark:bg-green-900/20 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-2xl">✅</span>
              <h3 className="font-semibold text-green-800 dark:text-green-400">
                Strongest Support
              </h3>
            </div>
            {aragalaData.strongest_support?.house ? (
              <>
                <p className="text-2xl font-bold text-green-600 dark:text-green-400">
                  House {aragalaData.strongest_support.house}
                </p>
                <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                  Strength: {aragalaData.strongest_support.strength?.toFixed(1)}
                </p>
                <p className="text-xs text-gray-500 dark:text-gray-500 mt-2">
                  {aragalaData.strongest_support.significations?.slice(0, 3).join(', ')}
                </p>
              </>
            ) : (
              <p className="text-sm text-gray-500">No strong support</p>
            )}
          </div>

          {/* Strongest Obstruction */}
          <div className="p-4 bg-red-50 dark:bg-red-900/20 rounded-lg">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-2xl">⚠️</span>
              <h3 className="font-semibold text-red-800 dark:text-red-400">
                Strongest Obstruction
              </h3>
            </div>
            {aragalaData.strongest_obstruction?.house ? (
              <>
                <p className="text-2xl font-bold text-red-600 dark:text-red-400">
                  House {aragalaData.strongest_obstruction.house}
                </p>
                <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                  Strength: {aragalaData.strongest_obstruction.strength?.toFixed(1)}
                </p>
                <p className="text-xs text-gray-500 dark:text-gray-500 mt-2">
                  {aragalaData.strongest_obstruction.significations?.slice(0, 3).join(', ')}
                </p>
              </>
            ) : (
              <p className="text-sm text-gray-500">No strong obstruction</p>
            )}
          </div>
        </div>

        {/* Key Insights */}
        {aragalaData.key_insights && aragalaData.key_insights.length > 0 && (
          <div className="p-4 bg-blue-50 dark:bg-blue-900/20 rounded-lg mb-4">
            <h3 className="font-semibold text-blue-800 dark:text-blue-400 mb-2">
              💡 Key Insights
            </h3>
            <ul className="space-y-1">
              {aragalaData.key_insights.map((insight: string, idx: number) => (
                <li key={idx} className="text-sm text-gray-700 dark:text-gray-300">
                  • {insight}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Recommendations */}
        {aragalaData.recommendations && aragalaData.recommendations.length > 0 && (
          <div className="p-4 bg-purple-50 dark:bg-purple-900/20 rounded-lg">
            <h3 className="font-semibold text-purple-800 dark:text-purple-400 mb-2">
              📋 Recommendations
            </h3>
            <ul className="space-y-1">
              {aragalaData.recommendations.map((rec: string, idx: number) => (
                <li key={idx} className="text-sm text-gray-700 dark:text-gray-300">
                  {rec}
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {/* House-wise Aragala */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {Object.entries(aragalaData.house_wise_aragala || {}).map(([key, house]: [string, any]) => (
          <div
            key={key}
            className="bg-white dark:bg-gray-800 rounded-lg shadow p-4"
          >
            {/* House Header */}
            <div className="mb-4 pb-3 border-b border-gray-200 dark:border-gray-700">
              <div className="flex justify-between items-start">
                <div>
                  <h3 className="text-lg font-bold text-gray-800 dark:text-white">
                    House {house.reference_house}
                  </h3>
                  <p className="text-xs text-gray-500 dark:text-gray-400">
                    {house.house_significations?.slice(0, 2).join(', ')}
                  </p>
                </div>
                <div className="text-right">
                  <p className={`text-sm font-semibold ${
                    house.net_strength > 0 
                      ? 'text-green-600 dark:text-green-400' 
                      : house.net_strength < 0
                      ? 'text-red-600 dark:text-red-400'
                      : 'text-gray-600 dark:text-gray-400'
                  }`}>
                    {house.net_strength > 0 ? '+' : ''}{house.net_strength?.toFixed(0)}
                  </p>
                  <p className="text-xs text-gray-500 dark:text-gray-400">Net</p>
                </div>
              </div>
            </div>

            {/* Aragala Positions */}
            <div className="space-y-3">
              {/* Primary */}
              {house.primary?.present && (
                <div className="p-2 bg-gray-50 dark:bg-gray-900/50 rounded">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-lg">{getTypeIcon(house.primary.type)}</span>
                    <span className="text-xs font-semibold text-gray-700 dark:text-gray-300">
                      Primary (House {house.primary.house_number})
                    </span>
                  </div>
                  <div className="text-xs text-gray-600 dark:text-gray-400">
                    <p className="font-medium">{house.primary.planets?.join(', ') || 'None'}</p>
                    <p className={getStrengthColor(house.primary.strength, house.primary.type === 'subha')}>
                      Strength: {house.primary.strength?.toFixed(0)}
                    </p>
                    {house.primary.virodha_active && (
                      <p className="text-orange-600 dark:text-orange-400 text-xs mt-1">
                        ⚡ Virodha: {house.primary.virodha_planets?.join(', ')}
                      </p>
                    )}
                  </div>
                </div>
              )}

              {/* Secondary */}
              {house.secondary?.present && (
                <div className="p-2 bg-gray-50 dark:bg-gray-900/50 rounded">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-lg">{getTypeIcon(house.secondary.type)}</span>
                    <span className="text-xs font-semibold text-gray-700 dark:text-gray-300">
                      Secondary (House {house.secondary.house_number})
                    </span>
                  </div>
                  <div className="text-xs text-gray-600 dark:text-gray-400">
                    <p className="font-medium">{house.secondary.planets?.join(', ') || 'None'}</p>
                    <p className={getStrengthColor(house.secondary.strength, house.secondary.type === 'subha')}>
                      Strength: {house.secondary.strength?.toFixed(0)}
                    </p>
                    {house.secondary.virodha_active && (
                      <p className="text-orange-600 dark:text-orange-400 text-xs mt-1">
                        ⚡ Virodha: {house.secondary.virodha_planets?.join(', ')}
                      </p>
                    )}
                  </div>
                </div>
              )}

              {/* Tertiary */}
              {house.tertiary?.present && (
                <div className="p-2 bg-gray-50 dark:bg-gray-900/50 rounded">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-lg">{getTypeIcon(house.tertiary.type)}</span>
                    <span className="text-xs font-semibold text-gray-700 dark:text-gray-300">
                      Tertiary (House {house.tertiary.house_number})
                    </span>
                  </div>
                  <div className="text-xs text-gray-600 dark:text-gray-400">
                    <p className="font-medium">{house.tertiary.planets?.join(', ') || 'None'}</p>
                    <p className={getStrengthColor(house.tertiary.strength, house.tertiary.type === 'subha')}>
                      Strength: {house.tertiary.strength?.toFixed(0)}
                    </p>
                    {house.tertiary.virodha_active && (
                      <p className="text-orange-600 dark:text-orange-400 text-xs mt-1">
                        ⚡ Virodha: {house.tertiary.virodha_planets?.join(', ')}
                      </p>
                    )}
                  </div>
                </div>
              )}
            </div>

            {/* Overall Assessment */}
            <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-700">
              <p className="text-xs text-gray-600 dark:text-gray-400">
                {house.overall_assessment}
              </p>
            </div>
          </div>
        ))}
      </div>

      {/* Legend */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-4">
        <h3 className="font-semibold text-gray-800 dark:text-white mb-3">
          📖 Understanding Aragala
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div>
            <h4 className="font-medium text-gray-700 dark:text-gray-300 mb-2">Positions:</h4>
            <ul className="space-y-1 text-gray-600 dark:text-gray-400">
              <li>• <strong>Primary (2nd house)</strong>: Strongest intervention (3x)</li>
              <li>• <strong>Secondary (4th house)</strong>: Moderate intervention (2x)</li>
              <li>• <strong>Tertiary (11th house)</strong>: Weak intervention (1x)</li>
            </ul>
          </div>
          <div>
            <h4 className="font-medium text-gray-700 dark:text-gray-300 mb-2">Types:</h4>
            <ul className="space-y-1 text-gray-600 dark:text-gray-400">
              <li>✅ <strong>Subha</strong>: Benefic support (Jupiter, Venus, Mercury)</li>
              <li>⚠️ <strong>Papa</strong>: Malefic obstruction (Sun, Mars, Saturn, Rahu, Ketu)</li>
              <li>⚡ <strong>Virodha</strong>: Cancellation from opposite house</li>
            </ul>
          </div>
        </div>
        <p className="text-xs text-gray-500 dark:text-gray-500 mt-3 italic">
          Source: Jaimini Sutras - Critical for understanding event manifestation and hidden helps/obstacles
        </p>
      </div>
    </div>
  );
};

export default AragalaDisplay;
