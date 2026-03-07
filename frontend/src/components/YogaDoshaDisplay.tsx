import { useState, useEffect } from 'react';
import { AlertTriangle, CheckCircle, XCircle, Heart, Users, Baby, Sun, Activity } from 'lucide-react';

interface BirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
}

interface DoshaInfo {
  name: string;
  present: boolean;
  strength?: string;
  description: string;
  effects: string[];
  cancellations?: string[];
  remedies?: string[];
  details?: Record<string, any>;
}

interface DoshaResponse {
  chart_id: string;
  birth_data: Record<string, any>;
  doshas: DoshaInfo[];
  calculated_at: string;
}

interface YogaDoshaDisplayProps {
  birthData: BirthData;
}

const YogaDoshaDisplay: React.FC<YogaDoshaDisplayProps> = ({ birthData }) => {
  const [doshas, setDoshas] = useState<DoshaResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedDosha, setSelectedDosha] = useState<DoshaInfo | null>(null);

  useEffect(() => {
    fetchDoshas();
  }, [birthData]);

  const fetchDoshas = async () => {
    setLoading(true);
    setError(null);

    try {
      const API_BASE = import.meta.env.VITE_API_URL
          || (window.location.hostname === 'localhost'
              ? 'http://localhost:8000'
              : `${window.location.origin}/api`);
      const API_URL = `${API_BASE}/api/v1`;
      const response = await fetch(`${API_URL}/yogas/doshas`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(birthData),
      });

      if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();
      setDoshas(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch doshas');
      console.error('Error fetching doshas:', err);
    } finally {
      setLoading(false);
    }
  };

  const getDoshaIcon = (doshaName: string) => {
    if (doshaName.includes('Manglik')) return <Heart className="w-5 h-5" />;
    if (doshaName.includes('Kaal Sarp')) return <AlertTriangle className="w-5 h-5" />;
    if (doshaName.includes('Putra')) return <Baby className="w-5 h-5" />;
    if (doshaName.includes('Pitra')) return <Sun className="w-5 h-5" />;
    if (doshaName.includes('Arishta')) return <Activity className="w-5 h-5" />;
    return <AlertTriangle className="w-5 h-5" />;
  };

  const getStrengthColor = (strength?: string) => {
    if (!strength) return 'bg-gray-100 text-gray-700';
    switch (strength.toLowerCase()) {
      case 'very strong':
        return 'bg-red-100 text-red-800';
      case 'strong':
        return 'bg-orange-100 text-orange-800';
      case 'moderate':
        return 'bg-yellow-100 text-yellow-800';
      case 'weak':
        return 'bg-green-100 text-green-800';
      default:
        return 'bg-gray-100 text-gray-700';
    }
  };

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center py-12">
        <div className="animate-spin h-12 w-12 border-4 border-blue-500 border-t-transparent rounded-full mb-4"></div>
        <p className="text-gray-600">Analyzing doshas and yogas...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6">
        <div className="flex items-start gap-3">
          <XCircle className="w-6 h-6 text-red-500 flex-shrink-0 mt-0.5" />
          <div>
            <h3 className="text-lg font-semibold text-red-800 mb-2">Error Loading Doshas</h3>
            <p className="text-red-700 mb-4">{error}</p>
            <button
              onClick={fetchDoshas}
              className="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors"
            >
              Try Again
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (!doshas) {
    return null;
  }

  const presentDoshas = doshas.doshas.filter(d => d.present);
  const absentDoshas = doshas.doshas.filter(d => !d.present);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Yoga & Dosha Analysis</h2>
        <p className="text-gray-600">
          Comprehensive analysis of doshas (malefic combinations) for {birthData.name}
        </p>
        <div className="mt-4 flex flex-wrap gap-4 text-sm">
          <div>
            <span className="text-gray-500">Chart ID:</span>
            <span className="ml-2 font-mono text-gray-700">{doshas.chart_id.substring(0, 8)}...</span>
          </div>
          <div>
            <span className="text-gray-500">Calculated:</span>
            <span className="ml-2 text-gray-700">{new Date(doshas.calculated_at).toLocaleString()}</span>
          </div>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center gap-3 mb-2">
            <AlertTriangle className="w-8 h-8 text-orange-500" />
            <div>
              <p className="text-sm text-gray-600">Total Doshas</p>
              <p className="text-2xl font-bold text-gray-900">{doshas.doshas.length}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center gap-3 mb-2">
            <XCircle className="w-8 h-8 text-red-500" />
            <div>
              <p className="text-sm text-gray-600">Present</p>
              <p className="text-2xl font-bold text-red-700">{presentDoshas.length}</p>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center gap-3 mb-2">
            <CheckCircle className="w-8 h-8 text-green-500" />
            <div>
              <p className="text-sm text-gray-600">Clear</p>
              <p className="text-2xl font-bold text-green-700">{absentDoshas.length}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Present Doshas */}
      {presentDoshas.length > 0 && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h3 className="text-xl font-bold text-gray-900 mb-4 flex items-center gap-2">
            <AlertTriangle className="w-6 h-6 text-red-500" />
            Detected Doshas
          </h3>
          <div className="space-y-4">
            {presentDoshas.map((dosha, index) => (
              <div
                key={index}
                className="border border-red-200 rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer"
                onClick={() => setSelectedDosha(dosha)}
              >
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center gap-3">
                    <div className="text-red-500">
                      {getDoshaIcon(dosha.name)}
                    </div>
                    <div>
                      <h4 className="font-semibold text-lg text-gray-900">{dosha.name}</h4>
                      {dosha.strength && (
                        <span className={`inline-block px-2 py-1 rounded text-xs font-medium mt-1 ${getStrengthColor(dosha.strength)}`}>
                          {dosha.strength}
                        </span>
                      )}
                    </div>
                  </div>
                  <XCircle className="w-5 h-5 text-red-500 flex-shrink-0" />
                </div>

                <p className="text-gray-700 mb-3">{dosha.description}</p>

                {dosha.effects && dosha.effects.length > 0 && (
                  <div className="mb-3">
                    <p className="text-sm font-semibold text-gray-700 mb-1">Effects:</p>
                    <ul className="list-disc list-inside text-sm text-gray-600 space-y-1">
                      {dosha.effects.slice(0, 3).map((effect, i) => (
                        <li key={i}>{effect}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {dosha.cancellations && dosha.cancellations.length > 0 && (
                  <div className="bg-green-50 border border-green-200 rounded p-3 mb-3">
                    <p className="text-sm font-semibold text-green-800 mb-1">Cancellation Conditions:</p>
                    <ul className="list-disc list-inside text-sm text-green-700 space-y-1">
                      {dosha.cancellations.map((cancel, i) => (
                        <li key={i}>{cancel}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {dosha.remedies && dosha.remedies.length > 0 && (
                  <div className="bg-blue-50 border border-blue-200 rounded p-3">
                    <p className="text-sm font-semibold text-blue-800 mb-1">Recommended Remedies:</p>
                    <ul className="list-disc list-inside text-sm text-blue-700 space-y-1">
                      {dosha.remedies.slice(0, 2).map((remedy, i) => (
                        <li key={i}>{remedy}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {dosha.details && Object.keys(dosha.details).length > 0 && (
                  <div className="mt-3 pt-3 border-t border-gray-200">
                    <p className="text-xs text-gray-500 mb-2">Technical Details:</p>
                    <div className="flex flex-wrap gap-2">
                      {Object.entries(dosha.details).map(([key, value]) => (
                        <span key={key} className="bg-gray-100 px-2 py-1 rounded text-xs text-gray-700">
                          {key}: {String(value)}
                        </span>
                      ))}
                    </div>
                  </div>
                )}

                <button
                  className="mt-3 text-sm text-blue-600 hover:text-blue-700 font-medium"
                  onClick={(e) => {
                    e.stopPropagation();
                    setSelectedDosha(dosha);
                  }}
                >
                  View Full Details →
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Clear Doshas */}
      {absentDoshas.length > 0 && (
        <div className="bg-white rounded-lg shadow-lg p-6">
          <h3 className="text-xl font-bold text-gray-900 mb-4 flex items-center gap-2">
            <CheckCircle className="w-6 h-6 text-green-500" />
            Clear Doshas (Not Present)
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {absentDoshas.map((dosha, index) => (
              <div
                key={index}
                className="border border-green-200 bg-green-50 rounded-lg p-3 flex items-center gap-2"
              >
                <CheckCircle className="w-5 h-5 text-green-600 flex-shrink-0" />
                <span className="text-sm text-gray-700">{dosha.name}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* No Doshas Message */}
      {presentDoshas.length === 0 && (
        <div className="bg-green-50 border border-green-200 rounded-lg p-8 text-center">
          <CheckCircle className="w-16 h-16 text-green-500 mx-auto mb-4" />
          <h3 className="text-xl font-bold text-green-900 mb-2">Excellent News!</h3>
          <p className="text-green-700">
            No major doshas detected in this birth chart. This is a positive indication for overall well-being.
          </p>
        </div>
      )}

      {/* Detailed Dosha Modal */}
      {selectedDosha && (
        <div
          className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50"
          onClick={() => setSelectedDosha(null)}
        >
          <div
            className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="p-6">
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-3">
                  <div className="text-red-500">
                    {getDoshaIcon(selectedDosha.name)}
                  </div>
                  <div>
                    <h3 className="text-2xl font-bold text-gray-900">{selectedDosha.name}</h3>
                    {selectedDosha.strength && (
                      <span className={`inline-block px-3 py-1 rounded text-sm font-medium mt-2 ${getStrengthColor(selectedDosha.strength)}`}>
                        Strength: {selectedDosha.strength}
                      </span>
                    )}
                  </div>
                </div>
                <button
                  onClick={() => setSelectedDosha(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <XCircle className="w-6 h-6" />
                </button>
              </div>

              <div className="space-y-4">
                <div>
                  <h4 className="font-semibold text-gray-900 mb-2">Description</h4>
                  <p className="text-gray-700">{selectedDosha.description}</p>
                </div>

                {selectedDosha.effects && selectedDosha.effects.length > 0 && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Effects</h4>
                    <ul className="list-disc list-inside text-gray-700 space-y-1">
                      {selectedDosha.effects.map((effect, i) => (
                        <li key={i}>{effect}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {selectedDosha.cancellations && selectedDosha.cancellations.length > 0 && (
                  <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                    <h4 className="font-semibold text-green-900 mb-2">Cancellation Conditions</h4>
                    <ul className="list-disc list-inside text-green-800 space-y-1">
                      {selectedDosha.cancellations.map((cancel, i) => (
                        <li key={i}>{cancel}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {selectedDosha.remedies && selectedDosha.remedies.length > 0 && (
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                    <h4 className="font-semibold text-blue-900 mb-2">Recommended Remedies</h4>
                    <ul className="list-disc list-inside text-blue-800 space-y-1">
                      {selectedDosha.remedies.map((remedy, i) => (
                        <li key={i}>{remedy}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {selectedDosha.details && Object.keys(selectedDosha.details).length > 0 && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-2">Technical Details</h4>
                    <div className="bg-gray-50 rounded-lg p-4">
                      <pre className="text-sm text-gray-700 overflow-x-auto">
                        {JSON.stringify(selectedDosha.details, null, 2)}
                      </pre>
                    </div>
                  </div>
                )}
              </div>

              <div className="mt-6 flex justify-end">
                <button
                  onClick={() => setSelectedDosha(null)}
                  className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default YogaDoshaDisplay;
