import React, { useState } from 'react';
import type { MarriageAnalysisResponse } from '../types/marriage-analysis.types';
import { Card, CardHeader, CardTitle, CardDescription, CardContent } from './ui/card';
import { Badge } from './ui/badge';

interface MarriageAnalysisDisplayProps {
  analysis: MarriageAnalysisResponse;
  loading?: boolean;
}

export const MarriageAnalysisDisplay: React.FC<MarriageAnalysisDisplayProps> = ({
  analysis,
  loading = false,
}) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'confidence' | 'dosha' | 'timing'>('overview');

  if (loading) {
    return (
      <div className="flex items-center justify-center py-12">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-indigo-600"></div>
      </div>
    );
  }

  if (!analysis) {
    return null;
  }

  const { confidence, kuja_dosha, birth_time_sensitivity, timing_windows } = analysis;

  // Get confidence level color
  const getConfidenceLevelColor = (level: string) => {
    switch (level) {
      case 'Very High':
        return 'bg-green-100 text-green-800 border-green-300';
      case 'Good':
        return 'bg-blue-100 text-blue-800 border-blue-300';
      case 'Moderate':
        return 'bg-yellow-100 text-yellow-800 border-yellow-300';
      case 'Challenging':
        return 'bg-orange-100 text-orange-800 border-orange-300';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-300';
    }
  };

  // Get severity color
  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'None':
        return 'bg-green-100 text-green-800';
      case 'Low':
        return 'bg-blue-100 text-blue-800';
      case 'Medium':
        return 'bg-yellow-100 text-yellow-800';
      case 'High':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  // Get timing confidence color
  const getTimingConfidenceColor = (confidence: string) => {
    switch (confidence) {
      case 'High':
        return 'text-green-600';
      case 'Medium':
        return 'text-yellow-600';
      case 'Low':
        return 'text-red-600';
      default:
        return 'text-gray-600';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header with Overall Score */}
      <Card className="border-2 border-indigo-200">
        <CardContent className="py-6">
          <div className="flex items-center justify-between">
            <div className="flex-1">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">
                Marriage Analysis
              </h2>
              <p className="text-gray-600">{confidence.verdict}</p>
            </div>
            <div className="text-center">
              <div className="text-5xl font-bold text-indigo-600 mb-2">
                {confidence.total_score.toFixed(1)}
              </div>
              <div className={`inline-block px-4 py-1 rounded-full text-sm font-semibold border ${getConfidenceLevelColor(confidence.level)}`}>
                {confidence.level}
              </div>
            </div>
          </div>

          {/* Badges */}
          {confidence.badges && confidence.badges.length > 0 && (
            <div className="flex flex-wrap gap-2 mt-4">
              {confidence.badges.map((badge, idx) => (
                <Badge key={idx} className="bg-indigo-100 text-indigo-800 border-indigo-300">
                  {badge}
                </Badge>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex space-x-8">
          {['overview', 'confidence', 'dosha', 'timing'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab as any)}
              className={`
                whitespace-nowrap py-4 px-1 border-b-2 font-medium text-sm
                ${activeTab === tab
                  ? 'border-indigo-500 text-indigo-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }
              `}
            >
              {tab.charAt(0).toUpperCase() + tab.slice(1)}
            </button>
          ))}
        </nav>
      </div>

      {/* Overview Tab */}
      {activeTab === 'overview' && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {/* Confidence Summary */}
          <Card>
            <CardHeader>
              <CardTitle>📊 Confidence Score</CardTitle>
              <CardDescription>Multi-system analysis (5 layers)</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {confidence.layer_scores.map((layer, idx) => (
                  <div key={idx} className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-700">{layer.layer}</span>
                    <div className="flex items-center gap-2">
                      <div className="w-32 bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-indigo-600 h-2 rounded-full"
                          style={{ width: `${(layer.score / layer.max_score) * 100}%` }}
                        ></div>
                      </div>
                      <span className="text-sm font-semibold text-gray-900 w-16 text-right">
                        {layer.score.toFixed(1)}/{layer.max_score}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          {/* Kuja Dosha Summary */}
          <Card>
            <CardHeader>
              <CardTitle>🔴 Kuja Dosha</CardTitle>
              <CardDescription>Manglik analysis</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-700">Status</span>
                  <Badge className={getSeverityColor(kuja_dosha.severity)}>
                    {kuja_dosha.present ? kuja_dosha.severity : 'Not Present'}
                  </Badge>
                </div>
                <div className="text-sm text-gray-600">
                  <p><strong>Mars D1:</strong> House {kuja_dosha.mars_d1_house} ({kuja_dosha.mars_d1_sign})</p>
                  <p><strong>Mars D9:</strong> House {kuja_dosha.mars_d9_house} ({kuja_dosha.mars_d9_sign})</p>
                </div>
                {kuja_dosha.mitigations.length > 0 && (
                  <div>
                    <p className="text-sm font-semibold text-gray-700 mb-2">Mitigations:</p>
                    <p className="text-xs text-gray-600">{kuja_dosha.mitigations.length} factors identified</p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Birth Time Sensitivity */}
          <Card>
            <CardHeader>
              <CardTitle>⏰ Birth Time Sensitivity</CardTitle>
              <CardDescription>Timing prediction reliability</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-700">Lagna Degree</span>
                  <span className="text-sm font-semibold text-gray-900">
                    {birth_time_sensitivity.lagna_degree.toFixed(2)}°
                  </span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-700">Boundary Risk</span>
                  <Badge className={
                    birth_time_sensitivity.sign_boundary_risk === 'Low' ? 'bg-green-100 text-green-800' :
                    birth_time_sensitivity.sign_boundary_risk === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-red-100 text-red-800'
                  }>
                    {birth_time_sensitivity.sign_boundary_risk}
                  </Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-gray-700">Timing Confidence</span>
                  <span className={`text-sm font-bold ${getTimingConfidenceColor(birth_time_sensitivity.timing_confidence)}`}>
                    {birth_time_sensitivity.timing_confidence}
                  </span>
                </div>
                {birth_time_sensitivity.rectification_recommended && (
                  <div className="mt-3 p-3 bg-yellow-50 border border-yellow-200 rounded-md">
                    <p className="text-xs text-yellow-800">
                      ⚠️ Birth time rectification recommended for more accurate timing predictions
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>

          {/* Timing Windows Summary */}
          <Card>
            <CardHeader>
              <CardTitle>📅 Timing Windows</CardTitle>
              <CardDescription>Multi-system convergence</CardDescription>
            </CardHeader>
            <CardContent>
              {timing_windows ? (
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-700">Convergence Found</span>
                    <Badge className={timing_windows.convergence_found ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'}>
                      {timing_windows.convergence_found ? 'Yes' : 'No'}
                    </Badge>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-700">High Probability Windows</span>
                    <span className="text-sm font-semibold text-gray-900">{timing_windows.high_probability.length}</span>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-gray-700">Moderate Probability</span>
                    <span className="text-sm font-semibold text-gray-900">{timing_windows.moderate_probability.length}</span>
                  </div>
                  {timing_windows.strongest_window && (
                    <div className="mt-3 p-3 bg-indigo-50 border border-indigo-200 rounded-md">
                      <p className="text-xs font-semibold text-indigo-900 mb-1">Strongest Window:</p>
                      <p className="text-xs text-indigo-800">
                        {new Date(timing_windows.strongest_window.start_date).toLocaleDateString()} - {new Date(timing_windows.strongest_window.end_date).toLocaleDateString()}
                      </p>
                      <p className="text-xs text-indigo-600 mt-1">
                        Confidence: {timing_windows.strongest_window.confidence_score}/100
                      </p>
                    </div>
                  )}
                </div>
              ) : (
                <p className="text-sm text-gray-600">{analysis.timing_windows_note || 'Not available'}</p>
              )}
            </CardContent>
          </Card>
        </div>
      )}

      {/* Confidence Details Tab */}
      {activeTab === 'confidence' && (
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle>Layer-by-Layer Analysis</CardTitle>
              <CardDescription>Detailed breakdown of 5-system scoring</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-6">
                {confidence.layer_scores.map((layer, idx) => (
                  <div key={idx} className="border-l-4 border-indigo-500 pl-4">
                    <div className="flex items-center justify-between mb-2">
                      <h4 className="font-semibold text-gray-900">{layer.layer}</h4>
                      <span className="text-lg font-bold text-indigo-600">
                        {layer.score.toFixed(1)}/{layer.max_score}
                      </span>
                    </div>
                    <p className="text-sm text-gray-700 mb-2">{layer.interpretation}</p>
                    {Object.keys(layer.details).length > 0 && (
                      <div className="text-xs text-gray-600 bg-gray-50 p-2 rounded">
                        {JSON.stringify(layer.details, null, 2)}
                      </div>
                    )}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <Card>
              <CardHeader>
                <CardTitle className="text-green-600">✨ Strengths</CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {confidence.strengths.map((strength, idx) => (
                    <li key={idx} className="flex items-start gap-2 text-sm text-gray-700">
                      <span className="text-green-500 mt-0.5">✓</span>
                      <span>{strength}</span>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="text-orange-600">⚠️ Challenges</CardTitle>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {confidence.challenges.map((challenge, idx) => (
                    <li key={idx} className="flex items-start gap-2 text-sm text-gray-700">
                      <span className="text-orange-500 mt-0.5">!</span>
                      <span>{challenge}</span>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <CardTitle>💡 Recommendations</CardTitle>
            </CardHeader>
            <CardContent>
              <ol className="space-y-2">
                {confidence.recommendations.map((rec, idx) => (
                  <li key={idx} className="flex items-start gap-3 text-sm text-gray-700">
                    <span className="bg-indigo-100 text-indigo-600 rounded-full w-6 h-6 flex items-center justify-center text-xs font-semibold flex-shrink-0">
                      {idx + 1}
                    </span>
                    <span>{rec}</span>
                  </li>
                ))}
              </ol>
            </CardContent>
          </Card>
        </div>
      )}

      {/* Kuja Dosha Details Tab */}
      {activeTab === 'dosha' && (
        <Card>
          <CardHeader>
            <CardTitle>Kuja Dosha (Manglik) Analysis</CardTitle>
            <CardDescription>Complete Mars position analysis</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                <div>
                  <p className="text-sm font-medium text-gray-500 mb-1">Status</p>
                  <Badge className={`${getSeverityColor(kuja_dosha.severity)} text-lg px-4 py-2`}>
                    {kuja_dosha.present ? `${kuja_dosha.severity} Dosha` : 'No Dosha'}
                  </Badge>
                </div>
                <div>
                  <p className="text-sm font-medium text-gray-500 mb-1">Mars in D1</p>
                  <p className="text-lg font-semibold text-gray-900">
                    House {kuja_dosha.mars_d1_house} - {kuja_dosha.mars_d1_sign}
                  </p>
                  <p className="text-sm text-gray-600">{kuja_dosha.mars_d1_dignity}</p>
                </div>
                <div>
                  <p className="text-sm font-medium text-gray-500 mb-1">Mars in D9</p>
                  <p className="text-lg font-semibold text-gray-900">
                    House {kuja_dosha.mars_d9_house} - {kuja_dosha.mars_d9_sign}
                  </p>
                </div>
              </div>

              {kuja_dosha.mitigations.length > 0 && (
                <div>
                  <h4 className="font-semibold text-gray-900 mb-3">Mitigating Factors</h4>
                  <ul className="space-y-2">
                    {kuja_dosha.mitigations.map((mitigation, idx) => (
                      <li key={idx} className="flex items-start gap-2 text-sm text-gray-700">
                        <span className="text-blue-500 mt-0.5">🛡️</span>
                        <span>{mitigation}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="bg-indigo-50 border border-indigo-200 rounded-lg p-4">
                <p className="text-sm font-semibold text-indigo-900 mb-2">Recommendation:</p>
                <p className="text-sm text-indigo-800">{kuja_dosha.recommendation}</p>
              </div>

              <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                <p className="text-xs text-gray-600 italic">{kuja_dosha.note}</p>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Timing Windows Details Tab */}
      {activeTab === 'timing' && (
        <div className="space-y-6">
          {timing_windows ? (
            <>
              {timing_windows.high_probability.length > 0 && (
                <Card>
                  <CardHeader>
                    <CardTitle className="text-green-600">High Probability Windows</CardTitle>
                    <CardDescription>3-4 systems converge (85-95% confidence)</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {timing_windows.high_probability.map((window, idx) => (
                        <div key={idx} className="border border-green-200 rounded-lg p-4 bg-green-50">
                          <div className="flex items-center justify-between mb-2">
                            <h4 className="font-semibold text-gray-900">
                              {new Date(window.start_date).toLocaleDateString()} - {new Date(window.end_date).toLocaleDateString()}
                            </h4>
                            <Badge className="bg-green-600 text-white">{window.confidence_score}/100</Badge>
                          </div>
                          <p className="text-sm text-gray-700 mb-2">{window.description}</p>
                          <div className="flex flex-wrap gap-2 mb-2">
                            {window.systems_supporting.map((system, sIdx) => (
                              <Badge key={sIdx} className="bg-white text-green-700 border-green-300">
                                {system}
                              </Badge>
                            ))}
                          </div>
                          <div className="text-xs text-gray-600">
                            {window.key_factors.map((factor, fIdx) => (
                              <p key={fIdx} className="mt-1">• {factor}</p>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )}

              {timing_windows.moderate_probability.length > 0 && (
                <Card>
                  <CardHeader>
                    <CardTitle className="text-yellow-600">Moderate Probability Windows</CardTitle>
                    <CardDescription>2 systems converge (55-75% confidence)</CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-4">
                      {timing_windows.moderate_probability.map((window, idx) => (
                        <div key={idx} className="border border-yellow-200 rounded-lg p-4 bg-yellow-50">
                          <div className="flex items-center justify-between mb-2">
                            <h4 className="font-semibold text-gray-900">
                              {new Date(window.start_date).toLocaleDateString()} - {new Date(window.end_date).toLocaleDateString()}
                            </h4>
                            <Badge className="bg-yellow-600 text-white">{window.confidence_score}/100</Badge>
                          </div>
                          <p className="text-sm text-gray-700 mb-2">{window.description}</p>
                          <div className="flex flex-wrap gap-2">
                            {window.systems_supporting.map((system, sIdx) => (
                              <Badge key={sIdx} className="bg-white text-yellow-700 border-yellow-300">
                                {system}
                              </Badge>
                            ))}
                          </div>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )}
            </>
          ) : (
            <Card>
              <CardContent className="py-12 text-center">
                <p className="text-gray-600">{analysis.timing_windows_note || 'Timing windows not available'}</p>
                {birth_time_sensitivity.rectification_recommended && (
                  <p className="text-sm text-yellow-700 mt-2">
                    Birth time rectification recommended for timing predictions
                  </p>
                )}
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </div>
  );
};

export default MarriageAnalysisDisplay;
