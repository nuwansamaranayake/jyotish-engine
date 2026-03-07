import { useState } from 'react';
import { Heart, Users, AlertTriangle, CheckCircle, XCircle, Star, TrendingUp } from 'lucide-react';

interface PersonBirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  gender: string;
}

interface KootaScore {
  name: string;
  points_obtained: number;
  max_points: number;
  percentage: number;
  compatibility: string;
  description: string;
  analysis: string;
}

interface DoshaMatchInfo {
  name: string;
  person1_has: boolean;
  person2_has: boolean;
  compatible: boolean;
  severity: string;
  description: string;
  recommendations: string[];
}

interface CompatibilityResponse {
  match_id: string;
  person1: any;
  person2: any;
  guna_milan: {
    koota_scores: KootaScore[];
    total_score: number;
    max_score: number;
    percentage: number;
    compatibility_grade: string;
    interpretation: string;
  };
  dosha_analysis: DoshaMatchInfo[];
  overall_compatibility: {
    score: number;
    max_score: number;
    rating: string;
    recommendation: string;
  };
  recommendations: string[];
  calculated_at: string;
}

const KundaliMatching: React.FC = () => {
  const [person1, setPerson1] = useState<PersonBirthData>({
    name: '',
    birth_datetime: '',
    latitude: 0,
    longitude: 0,
    location_name: '',
    timezone: 'Asia/Kolkata',
    gender: 'Male'
  });

  const [person2, setPerson2] = useState<PersonBirthData>({
    name: '',
    birth_datetime: '',
    latitude: 0,
    longitude: 0,
    location_name: '',
    timezone: 'Asia/Kolkata',
    gender: 'Female'
  });

  const [result, setResult] = useState<CompatibilityResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAnalyze = async () => {
    setLoading(true);
    setError(null);

    try {
      const API_BASE = import.meta.env.VITE_API_URL
          || (window.location.hostname === 'localhost'
              ? 'http://localhost:8000'
              : `${window.location.origin}/api`);
      const API_URL = `${API_BASE}/api/v1`;
      const response = await fetch(`${API_URL}/matching/analyze`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ person1, person2 }),
      });

      if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to analyze compatibility');
      console.error('Error analyzing compatibility:', err);
    } finally {
      setLoading(false);
    }
  };

  const getCompatibilityColor = (percentage: number) => {
    if (percentage >= 75) return 'text-green-600';
    if (percentage >= 60) return 'text-blue-600';
    if (percentage >= 50) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getCompatibilityBgColor = (percentage: number) => {
    if (percentage >= 75) return 'bg-green-100 border-green-300';
    if (percentage >= 60) return 'bg-blue-100 border-blue-300';
    if (percentage >= 50) return 'bg-yellow-100 border-yellow-300';
    return 'bg-red-100 border-red-300';
  };

  const getRatingIcon = (rating: string) => {
    if (rating.includes('Excellent')) return <Star className="w-8 h-8 text-green-500" />;
    if (rating.includes('Good')) return <TrendingUp className="w-8 h-8 text-blue-500" />;
    return <AlertTriangle className="w-8 h-8 text-yellow-500" />;
  };

  return (
    <div className="max-w-6xl mx-auto space-y-6">
      {/* Header */}
      <div className="bg-white rounded-lg shadow-lg p-6">
        <div className="flex items-center gap-3 mb-2">
          <Heart className="w-8 h-8 text-pink-500" />
          <h2 className="text-3xl font-bold text-gray-900">Kundali Matching</h2>
        </div>
        <p className="text-gray-600">
          Comprehensive compatibility analysis using Guna Milan (Ashtakoota) and dosha checks
        </p>
      </div>

      {!result ? (
        <>
          {/* Input Forms */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Person 1 Form */}
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4 flex items-center gap-2">
                <Users className="w-5 h-5 text-blue-500" />
                Person 1 Details
              </h3>
              <div className="space-y-4">
                <input
                  type="text"
                  placeholder="Name"
                  value={person1.name}
                  onChange={(e) => setPerson1({ ...person1, name: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
                <input
                  type="datetime-local"
                  value={person1.birth_datetime}
                  onChange={(e) => setPerson1({ ...person1, birth_datetime: e.target.value + ':00' })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
                <select
                  value={person1.gender}
                  onChange={(e) => setPerson1({ ...person1, gender: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                >
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                </select>
                <input
                  type="text"
                  placeholder="Location"
                  value={person1.location_name}
                  onChange={(e) => setPerson1({ ...person1, location_name: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                />
                <div className="grid grid-cols-2 gap-2">
                  <input
                    type="number"
                    placeholder="Latitude"
                    step="0.0001"
                    value={person1.latitude || ''}
                    onChange={(e) => setPerson1({ ...person1, latitude: parseFloat(e.target.value) })}
                    className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                  <input
                    type="number"
                    placeholder="Longitude"
                    step="0.0001"
                    value={person1.longitude || ''}
                    onChange={(e) => setPerson1({ ...person1, longitude: parseFloat(e.target.value) })}
                    className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                  />
                </div>
              </div>
            </div>

            {/* Person 2 Form */}
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4 flex items-center gap-2">
                <Users className="w-5 h-5 text-pink-500" />
                Person 2 Details
              </h3>
              <div className="space-y-4">
                <input
                  type="text"
                  placeholder="Name"
                  value={person2.name}
                  onChange={(e) => setPerson2({ ...person2, name: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent"
                />
                <input
                  type="datetime-local"
                  value={person2.birth_datetime}
                  onChange={(e) => setPerson2({ ...person2, birth_datetime: e.target.value + ':00' })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent"
                />
                <select
                  value={person2.gender}
                  onChange={(e) => setPerson2({ ...person2, gender: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent"
                >
                  <option value="Male">Male</option>
                  <option value="Female">Female</option>
                </select>
                <input
                  type="text"
                  placeholder="Location"
                  value={person2.location_name}
                  onChange={(e) => setPerson2({ ...person2, location_name: e.target.value })}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent"
                />
                <div className="grid grid-cols-2 gap-2">
                  <input
                    type="number"
                    placeholder="Latitude"
                    step="0.0001"
                    value={person2.latitude || ''}
                    onChange={(e) => setPerson2({ ...person2, latitude: parseFloat(e.target.value) })}
                    className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent"
                  />
                  <input
                    type="number"
                    placeholder="Longitude"
                    step="0.0001"
                    value={person2.longitude || ''}
                    onChange={(e) => setPerson2({ ...person2, longitude: parseFloat(e.target.value) })}
                    className="px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-pink-500 focus:border-transparent"
                  />
                </div>
              </div>
            </div>
          </div>

          {/* Analyze Button */}
          <div className="flex justify-center">
            <button
              onClick={handleAnalyze}
              disabled={loading || !person1.name || !person2.name}
              className="px-8 py-3 bg-gradient-to-r from-blue-600 to-pink-600 text-white rounded-lg font-semibold hover:from-blue-700 hover:to-pink-700 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2"
            >
              {loading ? (
                <>
                  <div className="animate-spin h-5 w-5 border-2 border-white border-t-transparent rounded-full"></div>
                  Analyzing...
                </>
              ) : (
                <>
                  <Heart className="w-5 h-5" />
                  Analyze Compatibility
                </>
              )}
            </button>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <div className="flex items-start gap-3">
                <XCircle className="w-6 h-6 text-red-500 flex-shrink-0" />
                <div>
                  <h4 className="font-semibold text-red-800 mb-1">Error</h4>
                  <p className="text-red-700">{error}</p>
                </div>
              </div>
            </div>
          )}
        </>
      ) : (
        <>
          {/* Results */}
          <div className="space-y-6">
            {/* Overall Score */}
            <div className={`border-2 rounded-lg p-8 ${getCompatibilityBgColor(result.guna_milan.percentage)}`}>
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-4">
                  {getRatingIcon(result.overall_compatibility.rating)}
                  <div>
                    <h3 className="text-2xl font-bold text-gray-900">{result.overall_compatibility.rating}</h3>
                    <p className="text-gray-700">{result.overall_compatibility.recommendation}</p>
                  </div>
                </div>
                <div className="text-right">
                  <div className={`text-5xl font-bold ${getCompatibilityColor(result.guna_milan.percentage)}`}>
                    {result.overall_compatibility.score}/10
                  </div>
                  <p className="text-sm text-gray-600 mt-1">Overall Score</p>
                </div>
              </div>
            </div>

            {/* Guna Milan Details */}
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4">Guna Milan (Ashtakoota) Analysis</h3>
              <div className="mb-6">
                <div className="flex justify-between items-center mb-2">
                  <span className="text-gray-700 font-medium">Total Score</span>
                  <span className={`text-2xl font-bold ${getCompatibilityColor(result.guna_milan.percentage)}`}>
                    {result.guna_milan.total_score} / {result.guna_milan.max_score}
                  </span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-4">
                  <div
                    className={`h-4 rounded-full transition-all ${
                      result.guna_milan.percentage >= 75 ? 'bg-green-500' :
                      result.guna_milan.percentage >= 60 ? 'bg-blue-500' :
                      result.guna_milan.percentage >= 50 ? 'bg-yellow-500' : 'bg-red-500'
                    }`}
                    style={{ width: `${result.guna_milan.percentage}%` }}
                  ></div>
                </div>
                <p className="text-sm text-gray-600 mt-2">{result.guna_milan.interpretation}</p>
              </div>

              {/* Individual Kootas */}
              <div className="space-y-3">
                {result.guna_milan.koota_scores.map((koota, index) => (
                  <div key={index} className="border border-gray-200 rounded-lg p-4">
                    <div className="flex justify-between items-start mb-2">
                      <div>
                        <h4 className="font-semibold text-gray-900">{koota.name}</h4>
                        <p className="text-sm text-gray-600">{koota.description}</p>
                      </div>
                      <div className="text-right">
                        <div className="text-lg font-bold text-gray-900">
                          {koota.points_obtained} / {koota.max_points}
                        </div>
                        <span className={`text-xs font-medium ${
                          koota.percentage >= 75 ? 'text-green-600' :
                          koota.percentage >= 50 ? 'text-blue-600' : 'text-yellow-600'
                        }`}>
                          {koota.compatibility}
                        </span>
                      </div>
                    </div>
                    <p className="text-sm text-gray-700 mt-2">{koota.analysis}</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Dosha Analysis */}
            <div className="bg-white rounded-lg shadow-lg p-6">
              <h3 className="text-xl font-bold text-gray-900 mb-4">Dosha Compatibility Analysis</h3>
              <div className="space-y-4">
                {result.dosha_analysis.map((dosha, index) => (
                  <div
                    key={index}
                    className={`border rounded-lg p-4 ${
                      dosha.compatible ? 'border-green-200 bg-green-50' : 'border-red-200 bg-red-50'
                    }`}
                  >
                    <div className="flex items-start justify-between mb-3">
                      <div className="flex items-center gap-3">
                        {dosha.compatible ? (
                          <CheckCircle className="w-6 h-6 text-green-600 flex-shrink-0" />
                        ) : (
                          <XCircle className="w-6 h-6 text-red-600 flex-shrink-0" />
                        )}
                        <div>
                          <h4 className="font-semibold text-gray-900">{dosha.name}</h4>
                          <p className="text-sm text-gray-600 mt-1">{dosha.description}</p>
                        </div>
                      </div>
                      <span className={`px-2 py-1 rounded text-xs font-medium ${
                        dosha.severity === 'None' ? 'bg-green-100 text-green-800' :
                        dosha.severity === 'Low' ? 'bg-yellow-100 text-yellow-800' :
                        dosha.severity === 'High' ? 'bg-red-100 text-red-800' :
                        'bg-gray-100 text-gray-800'
                      }`}>
                        {dosha.severity}
                      </span>
                    </div>

                    <div className="grid grid-cols-2 gap-4 mb-3 text-sm">
                      <div>
                        <span className="text-gray-600">Person 1:</span>
                        <span className={`ml-2 font-medium ${dosha.person1_has ? 'text-red-600' : 'text-green-600'}`}>
                          {dosha.person1_has ? 'Has Dosha' : 'Clear'}
                        </span>
                      </div>
                      <div>
                        <span className="text-gray-600">Person 2:</span>
                        <span className={`ml-2 font-medium ${dosha.person2_has ? 'text-red-600' : 'text-green-600'}`}>
                          {dosha.person2_has ? 'Has Dosha' : 'Clear'}
                        </span>
                      </div>
                    </div>

                    {dosha.recommendations.length > 0 && (
                      <div className="bg-white bg-opacity-50 rounded p-3">
                        <p className="text-sm font-semibold text-gray-700 mb-1">Recommendations:</p>
                        <ul className="list-disc list-inside text-sm text-gray-700 space-y-1">
                          {dosha.recommendations.map((rec, i) => (
                            <li key={i}>{rec}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </div>

            {/* Recommendations */}
            {result.recommendations.length > 0 && (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
                <h3 className="text-xl font-bold text-blue-900 mb-4 flex items-center gap-2">
                  <Star className="w-6 h-6" />
                  Recommendations
                </h3>
                <ul className="space-y-2">
                  {result.recommendations.map((rec, index) => (
                    <li key={index} className="flex items-start gap-2 text-blue-800">
                      <CheckCircle className="w-5 h-5 flex-shrink-0 mt-0.5" />
                      <span>{rec}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Back Button */}
            <div className="flex justify-center">
              <button
                onClick={() => {
                  setResult(null);
                  setError(null);
                }}
                className="px-6 py-2 bg-gray-600 text-white rounded-lg hover:bg-gray-700 transition-colors"
              >
                ← Back to Form
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
};

export default KundaliMatching;
