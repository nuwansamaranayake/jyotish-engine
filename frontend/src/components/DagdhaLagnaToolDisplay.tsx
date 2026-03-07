/**
 * Dagdha Lagna Muhurta Tool Component
 * 
 * Interactive tool for checking if a time has Dagdha Lagna (burnt ascendant)
 * Used for electional astrology (muhurta) timing selection
 */

import React, { useState } from 'react';
import { dagdhaLagnaAPI } from '../services/api';

interface DagdhaLagnaToolProps {
  initialLatitude?: number;
  initialLongitude?: number;
  initialLocation?: string;
}

const DagdhaLagnaToolDisplay: React.FC<DagdhaLagnaToolProps> = ({
  initialLatitude = 19.0760,
  initialLongitude = 72.8777,
  initialLocation = 'Mumbai'
}) => {
  const [dateTime, setDateTime] = useState<string>(
    new Date().toISOString().slice(0, 16)
  );
  const [latitude, setLatitude] = useState<number>(initialLatitude);
  const [longitude, setLongitude] = useState<number>(initialLongitude);
  const [locationName, setLocationName] = useState<string>(initialLocation);
  
  const [result, setResult] = useState<any>(null);
  const [todayStatus, setTodayStatus] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Load today's status on mount
  React.useEffect(() => {
    loadTodayStatus();
  }, [latitude, longitude]);

  const loadTodayStatus = async () => {
    try {
      const data = await dagdhaLagnaAPI.getTodayStatus(latitude, longitude);
      setTodayStatus(data);
    } catch (err: any) {
      console.error('Failed to load today status:', err);
    }
  };

  const checkMuhurta = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await dagdhaLagnaAPI.checkMuhurta(
        dateTime,
        latitude,
        longitude,
        locationName
      );
      setResult(data);
    } catch (err: any) {
      setError(err.userMessage || 'Failed to check muhurta');
      console.error('Dagdha check error:', err);
    } finally {
      setLoading(false);
    }
  };

  const getVerdictColor = (verdict: string) => {
    if (verdict?.includes('SAFE')) {
      return 'bg-green-50 dark:bg-green-900/20 border-green-500';
    }
    return 'bg-red-50 dark:bg-red-900/20 border-red-500';
  };

  const getVerdictIcon = (verdict: string) => {
    if (verdict?.includes('SAFE')) return '✅';
    return '❌';
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <h2 className="text-2xl font-bold text-gray-800 dark:text-white mb-2">
          🔥 Dagdha Lagna Checker
        </h2>
        <p className="text-sm text-gray-600 dark:text-gray-400">
          Electional astrology tool to check if a time has Dagdha Lagna (burnt ascendant)
        </p>
      </div>

      {/* Today's Status Card */}
      {todayStatus && (
        <div className="bg-gradient-to-r from-purple-50 to-blue-50 dark:from-purple-900/20 dark:to-blue-900/20 rounded-lg shadow p-6">
          <h3 className="text-lg font-bold text-gray-800 dark:text-white mb-3">
            📅 Today's Dagdha Status
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <p className="text-sm text-gray-600 dark:text-gray-400">Date</p>
              <p className="font-semibold text-gray-800 dark:text-white">
                {todayStatus.date}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600 dark:text-gray-400">Weekday</p>
              <p className="font-semibold text-gray-800 dark:text-white">
                {todayStatus.weekday}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-600 dark:text-gray-400">Dagdha Sign Today</p>
              <p className="font-bold text-red-600 dark:text-red-400 text-lg">
                {todayStatus.dagdha_sign_today}
              </p>
            </div>
          </div>
          <div className="mt-4 p-3 bg-white dark:bg-gray-800 rounded">
            <p className="text-sm text-gray-700 dark:text-gray-300">
              <strong>Safe Signs:</strong> {todayStatus.safe_signs?.join(', ')}
            </p>
            <p className="text-sm text-gray-600 dark:text-gray-400 mt-2">
              💡 {todayStatus.recommendation}
            </p>
          </div>
        </div>
      )}

      {/* Input Form */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <h3 className="text-lg font-bold text-gray-800 dark:text-white mb-4">
          Check Specific Time
        </h3>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Date & Time
            </label>
            <input
              type="datetime-local"
              value={dateTime}
              onChange={(e) => setDateTime(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg
                       bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Location Name
            </label>
            <input
              type="text"
              value={locationName}
              onChange={(e) => setLocationName(e.target.value)}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg
                       bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
              placeholder="e.g., Mumbai"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Latitude
            </label>
            <input
              type="number"
              step="0.0001"
              value={latitude}
              onChange={(e) => setLatitude(parseFloat(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg
                       bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Longitude
            </label>
            <input
              type="number"
              step="0.0001"
              value={longitude}
              onChange={(e) => setLongitude(parseFloat(e.target.value))}
              className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg
                       bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
            />
          </div>
        </div>

        <button
          onClick={checkMuhurta}
          disabled={loading}
          className="mt-4 w-full md:w-auto px-6 py-3 bg-blue-600 hover:bg-blue-700 
                   text-white font-semibold rounded-lg transition-colors
                   disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          {loading ? 'Checking...' : '🔍 Check Muhurta'}
        </button>

        {error && (
          <div className="mt-4 p-4 bg-red-50 dark:bg-red-900/20 rounded-lg">
            <p className="text-red-600 dark:text-red-400">❌ {error}</p>
          </div>
        )}
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-4">
          {/* Verdict Card */}
          <div className={`border-2 rounded-lg shadow p-6 ${getVerdictColor(result.analysis.final_verdict)}`}>
            <div className="flex items-center gap-3 mb-4">
              <span className="text-4xl">{getVerdictIcon(result.analysis.final_verdict)}</span>
              <div>
                <h3 className="text-2xl font-bold text-gray-800 dark:text-white">
                  {result.analysis.final_verdict}
                </h3>
                <p className="text-sm text-gray-600 dark:text-gray-400">
                  {result.analysis.weekday} - {result.analysis.ascendant_sign} Rising
                </p>
              </div>
            </div>

            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-4">
              <div>
                <p className="text-xs text-gray-600 dark:text-gray-400">Weekday</p>
                <p className="font-semibold">{result.analysis.weekday}</p>
              </div>
              <div>
                <p className="text-xs text-gray-600 dark:text-gray-400">Ascendant</p>
                <p className="font-semibold">{result.analysis.ascendant_sign}</p>
              </div>
              <div>
                <p className="text-xs text-gray-600 dark:text-gray-400">Dagdha Sign (Day)</p>
                <p className="font-semibold text-red-600 dark:text-red-400">
                  {result.analysis.dagdha_sign_for_day}
                </p>
              </div>
              <div>
                <p className="text-xs text-gray-600 dark:text-gray-400">Severity</p>
                <p className="font-semibold capitalize">{result.analysis.severity}</p>
              </div>
            </div>

            {/* Moon Cancellation Info */}
            {result.analysis.cancellation_present && (
              <div className="p-3 bg-green-100 dark:bg-green-900/30 rounded-lg mb-4">
                <p className="text-sm font-semibold text-green-800 dark:text-green-400">
                  ✨ Dagdha Cancelled!
                </p>
                <p className="text-xs text-green-700 dark:text-green-500 mt-1">
                  {result.analysis.cancellation_reason}
                </p>
                <p className="text-xs text-gray-600 dark:text-gray-400 mt-1">
                  Moon Sign: {result.analysis.moon_sign}
                </p>
              </div>
            )}

            <p className="text-sm text-gray-700 dark:text-gray-300 mb-4">
              {result.analysis.recommendation}
            </p>

            {/* Activity Suitability */}
            <div className="mt-4">
              <h4 className="font-semibold text-gray-800 dark:text-white mb-2">
                Activity Suitability:
              </h4>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {result.analysis.suitable_for?.map((activity: string, idx: number) => (
                  <div
                    key={idx}
                    className={`p-2 rounded text-sm ${
                      activity.startsWith('AVOID')
                        ? 'bg-red-100 dark:bg-red-900/30 text-red-800 dark:text-red-400'
                        : 'bg-green-100 dark:bg-green-900/30 text-green-800 dark:text-green-400'
                    }`}
                  >
                    {activity}
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Reference Table */}
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
            <h3 className="font-bold text-gray-800 dark:text-white mb-4">
              📖 Dagdha Lagna Reference
            </h3>
            <div className="overflow-x-auto">
              <table className="min-w-full text-sm">
                <thead className="bg-gray-50 dark:bg-gray-700">
                  <tr>
                    <th className="px-4 py-2 text-left text-gray-700 dark:text-gray-300">Weekday</th>
                    <th className="px-4 py-2 text-left text-gray-700 dark:text-gray-300">Dagdha Sign</th>
                    <th className="px-4 py-2 text-left text-gray-700 dark:text-gray-300">Safe Signs</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-200 dark:divide-gray-700">
                  {Object.entries(result.dagdha_table?.standard_table || {}).map(([day, sign]: [string, any]) => (
                    <tr key={day} className="hover:bg-gray-50 dark:hover:bg-gray-700/50">
                      <td className="px-4 py-2 font-medium">{day}</td>
                      <td className="px-4 py-2 text-red-600 dark:text-red-400 font-semibold">
                        {sign[0]}
                      </td>
                      <td className="px-4 py-2 text-xs text-gray-600 dark:text-gray-400">
                        All except {sign[0]}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="mt-4 p-3 bg-blue-50 dark:bg-blue-900/20 rounded-lg text-sm">
              <p className="font-semibold text-blue-800 dark:text-blue-400 mb-1">
                💡 Cancellation Rule (Dagdha Yoga Bhanga):
              </p>
              <p className="text-blue-700 dark:text-blue-500">
                When Moon is in the same sign as the ascendant, Dagdha is cancelled and the time becomes usable.
              </p>
            </div>

            <div className="mt-3 text-xs text-gray-500 dark:text-gray-500">
              <p><strong>Source:</strong> Muhurta Chintamani (Classical Text)</p>
              <p><strong>Usage:</strong> Avoid for marriage, business start, journeys, property deals</p>
              <p><strong>Note:</strong> Emergency situations and routine activities are not restricted</p>
            </div>
          </div>
        </div>
      )}

      {/* Quick Guide */}
      <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
        <h3 className="font-bold text-gray-800 dark:text-white mb-3">
          📚 Quick Guide
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
          <div>
            <h4 className="font-semibold text-gray-700 dark:text-gray-300 mb-2">
              ❌ Avoid During Dagdha:
            </h4>
            <ul className="space-y-1 text-gray-600 dark:text-gray-400">
              <li>• Marriage ceremonies</li>
              <li>• Business launches</li>
              <li>• Property transactions</li>
              <li>• Long journeys</li>
              <li>• Important contracts</li>
            </ul>
          </div>
          <div>
            <h4 className="font-semibold text-gray-700 dark:text-gray-300 mb-2">
              ✅ Acceptable During Dagdha:
            </h4>
            <ul className="space-y-1 text-gray-600 dark:text-gray-400">
              <li>• Demolition work</li>
              <li>• Debt repayment</li>
              <li>• Medical treatment</li>
              <li>• Breaking old patterns</li>
              <li>• Emergency situations</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
};

export default DagdhaLagnaToolDisplay;
