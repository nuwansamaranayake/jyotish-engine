import React, { useState, useMemo } from 'react';
import { Calendar, TrendingUp, Filter, Clock, Target, Lightbulb, AlertTriangle, CheckCircle2, Sparkles } from 'lucide-react';

interface DashaContext {
  mahadasha_lord: string;
  antardasha_lord: string;
  pratyantardasha_lord?: string;
  period_start: string;
  period_end: string;
  dasha_interpretation: string;
}

interface TransitContext {
  key_transits: string[];
  transit_strength: string;
  favorable_houses: number[];
  challenging_houses: number[];
}

interface EventPrediction {
  event_id: string;
  category: string;
  event_type: string;
  description: string;
  probability: number;
  confidence_level: string;
  timing_window_start: string;
  timing_window_end: string;
  peak_date?: string;
  dasha_context: DashaContext;
  transit_context: TransitContext;
  indicators: string[];
  potential_outcomes: string[];
  recommendations: string[];
  affected_areas: string[];
  impact_level: string;
}

interface MonthlyForecast {
  month: string;
  overall_rating: string;
  key_themes: string[];
  opportunities: string[];
  challenges: string[];
  best_dates: string[];
  caution_dates: string[];
  focus_areas: string[];
}

interface CategorySummary {
  category: string;
  overall_outlook: string;
  number_of_events: number;
  key_periods: Array<{ start: string; end: string; description: string }>;
  general_advice: string;
}

interface EventsData {
  prediction_period: { start: string; end: string };
  birth_info: { date: string; time: string; location: string };
  total_predictions: number;
  predictions: EventPrediction[];
  monthly_forecasts: MonthlyForecast[];
  category_summaries: { [key: string]: CategorySummary };
  overall_themes: string[];
  critical_dates: Array<{ date: string; significance: string }>;
  general_guidance: string;
}

interface EventsDisplayProps {
  eventsData: EventsData;
}

const EventsDisplay: React.FC<EventsDisplayProps> = ({ eventsData }) => {
  const [activeTab, setActiveTab] = useState<'predictions' | 'monthly' | 'categories'>('predictions');
  const [selectedCategory, setSelectedCategory] = useState<string>('all');
  const [minProbability, setMinProbability] = useState<number>(0.5);

  const categories = ['all', 'career', 'relationship', 'financial', 'health', 'spiritual', 'travel', 'education'];

  const filteredPredictions = useMemo(() => {
    return eventsData.predictions.filter(pred => {
      const categoryMatch = selectedCategory === 'all' || pred.category === selectedCategory;
      const probabilityMatch = pred.probability >= minProbability;
      return categoryMatch && probabilityMatch;
    });
  }, [eventsData.predictions, selectedCategory, minProbability]);

  const getCategoryIcon = (category: string) => {
    const icons: { [key: string]: React.ReactElement } = {
      career: <Target className="w-4 h-4" />,
      relationship: <Sparkles className="w-4 h-4" />,
      financial: <TrendingUp className="w-4 h-4" />,
      health: <CheckCircle2 className="w-4 h-4" />,
      spiritual: <Lightbulb className="w-4 h-4" />,
      travel: <Calendar className="w-4 h-4" />,
      education: <Filter className="w-4 h-4" />
    };
    return icons[category] || <Calendar className="w-4 h-4" />;
  };

  const getCategoryColor = (category: string): string => {
    const colors: { [key: string]: string } = {
      career: 'blue',
      relationship: 'pink',
      financial: 'green',
      health: 'red',
      spiritual: 'purple',
      travel: 'yellow',
      education: 'indigo'
    };
    return colors[category] || 'gray';
  };

  const getProbabilityColor = (probability: number): string => {
    if (probability >= 0.8) return 'text-green-600 bg-green-50';
    if (probability >= 0.65) return 'text-blue-600 bg-blue-50';
    if (probability >= 0.5) return 'text-yellow-600 bg-yellow-50';
    return 'text-gray-600 bg-gray-50';
  };

  const getConfidenceColor = (confidence: string): string => {
    const colors: { [key: string]: string } = {
      'High': 'bg-green-600 text-white',
      'Medium': 'bg-blue-600 text-white',
      'Low': 'bg-gray-500 text-white'
    };
    return colors[confidence] || 'bg-gray-500 text-white';
  };

  const getImpactBadgeColor = (impact: string): string => {
    const colors: { [key: string]: string } = {
      'major': 'bg-red-600 text-white',
      'significant': 'bg-orange-600 text-white',
      'moderate': 'bg-blue-600 text-white',
      'minor': 'bg-gray-500 text-white'
    };
    return colors[impact] || 'bg-gray-500 text-white';
  };

  const getRatingColor = (rating: string): string => {
    const colors: { [key: string]: string } = {
      'excellent': 'bg-green-500',
      'good': 'bg-blue-500',
      'average': 'bg-gray-500',
      'challenging': 'bg-orange-500',
      'difficult': 'bg-red-500'
    };
    return colors[rating] || 'bg-gray-500';
  };

  const getOutlookColor = (outlook: string): string => {
    const colors: { [key: string]: string } = {
      'positive': 'text-green-600 bg-green-50 border-green-200',
      'neutral': 'text-blue-600 bg-blue-50 border-blue-200',
      'challenging': 'text-orange-600 bg-orange-50 border-orange-200'
    };
    return colors[outlook] || 'text-gray-600 bg-gray-50 border-gray-200';
  };

  const renderPredictions = () => {
    return (
      <div className="space-y-6">
        {/* Filters */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
          <div className="flex flex-wrap items-center gap-4">
            <div className="flex items-center gap-2">
              <Filter className="w-5 h-5 text-gray-600" />
              <span className="font-semibold text-gray-700">Filters:</span>
            </div>
            
            {/* Category Filter */}
            <div className="flex gap-2 flex-wrap">
              {categories.map(cat => (
                <button
                  key={cat}
                  onClick={() => setSelectedCategory(cat)}
                  className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                    selectedCategory === cat
                      ? `bg-${getCategoryColor(cat)}-600 text-white`
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  }`}
                  style={selectedCategory === cat ? { backgroundColor: `var(--${getCategoryColor(cat)}-600)` } : {}}
                >
                  <div className="flex items-center gap-2">
                    {getCategoryIcon(cat)}
                    <span className="capitalize">{cat}</span>
                  </div>
                </button>
              ))}
            </div>
            
            {/* Probability Filter */}
            <div className="flex items-center gap-3 ml-auto">
              <label className="text-sm font-medium text-gray-700">Min Probability:</label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.05"
                value={minProbability}
                onChange={(e) => setMinProbability(parseFloat(e.target.value))}
                className="w-32"
              />
              <span className="text-sm font-semibold text-gray-700">{(minProbability * 100).toFixed(0)}%</span>
            </div>
          </div>
          
          <div className="mt-4 text-sm text-gray-600">
            Showing {filteredPredictions.length} of {eventsData.total_predictions} predictions
          </div>
        </div>

        {/* Predictions List */}
        <div className="space-y-4">
          {filteredPredictions.length === 0 ? (
            <div className="bg-gray-50 border border-gray-200 rounded-lg p-12 text-center">
              <AlertTriangle className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600 text-lg">No predictions match your current filters</p>
              <p className="text-gray-500 text-sm mt-2">Try adjusting the category or probability threshold</p>
            </div>
          ) : (
            filteredPredictions.map((pred) => {
              const color = getCategoryColor(pred.category);
              return (
                <div
                  key={pred.event_id}
                  className="bg-white border-2 border-gray-200 rounded-lg p-6 hover:shadow-xl transition-shadow"
                >
                  {/* Header */}
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-start gap-3 flex-1">
                      <div className={`p-3 bg-${color}-100 rounded-lg`} style={{ backgroundColor: `var(--${color}-100)` }}>
                        {getCategoryIcon(pred.category)}
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-2">
                          <h3 className="text-xl font-bold text-gray-800">{pred.event_type}</h3>
                          <span className={`px-3 py-1 rounded-full text-xs font-bold uppercase ${getImpactBadgeColor(pred.impact_level)}`}>
                            {pred.impact_level} Impact
                          </span>
                        </div>
                        <p className="text-gray-700 font-medium">{pred.description}</p>
                      </div>
                    </div>
                    
                    {/* Probability & Confidence */}
                    <div className="flex flex-col items-end gap-2">
                      <div className={`px-4 py-2 rounded-lg font-bold text-2xl ${getProbabilityColor(pred.probability)}`}>
                        {(pred.probability * 100).toFixed(0)}%
                      </div>
                      <span className={`px-3 py-1 rounded-full text-xs font-bold ${getConfidenceColor(pred.confidence_level)}`}>
                        {pred.confidence_level} Confidence
                      </span>
                    </div>
                  </div>

                  {/* Timing */}
                  <div className="mb-4 p-4 bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg border border-indigo-200">
                    <div className="flex items-center gap-2 mb-2">
                      <Clock className="w-5 h-5 text-indigo-600" />
                      <span className="font-semibold text-indigo-800">Timing Window</span>
                    </div>
                    <div className="grid grid-cols-3 gap-4 text-sm">
                      <div>
                        <div className="text-gray-600 font-medium">Start</div>
                        <div className="font-semibold text-gray-800">{pred.timing_window_start}</div>
                      </div>
                      {pred.peak_date && (
                        <div>
                          <div className="text-gray-600 font-medium">Peak</div>
                          <div className="font-semibold text-indigo-600">{pred.peak_date}</div>
                        </div>
                      )}
                      <div>
                        <div className="text-gray-600 font-medium">End</div>
                        <div className="font-semibold text-gray-800">{pred.timing_window_end}</div>
                      </div>
                    </div>
                  </div>

                  {/* Dasha Context */}
                  <div className="mb-4 p-4 bg-yellow-50 rounded-lg border border-yellow-200">
                    <div className="font-semibold text-yellow-800 mb-2">Dasha Period</div>
                    <div className="text-sm text-gray-700">
                      <span className="font-medium">Mahadasha:</span> {pred.dasha_context.mahadasha_lord} | 
                      <span className="font-medium ml-2">Antardasha:</span> {pred.dasha_context.antardasha_lord}
                      {pred.dasha_context.pratyantardasha_lord && (
                        <> | <span className="font-medium">Pratyantar:</span> {pred.dasha_context.pratyantardasha_lord}</>
                      )}
                    </div>
                    <div className="text-sm text-gray-600 mt-1 italic">{pred.dasha_context.dasha_interpretation}</div>
                  </div>

                  {/* Grid Layout for Details */}
                  <div className="grid md:grid-cols-2 gap-4 mb-4">
                    {/* Potential Outcomes */}
                    <div>
                      <div className="font-semibold text-gray-800 mb-2 flex items-center gap-2">
                        <Target className="w-4 h-4 text-green-600" />
                        Potential Outcomes
                      </div>
                      <ul className="space-y-1">
                        {pred.potential_outcomes.map((outcome, idx) => (
                          <li key={idx} className="text-sm text-gray-700 flex items-start gap-2">
                            <span className="text-green-600 mt-1">•</span>
                            <span>{outcome}</span>
                          </li>
                        ))}
                      </ul>
                    </div>

                    {/* Affected Areas */}
                    <div>
                      <div className="font-semibold text-gray-800 mb-2 flex items-center gap-2">
                        <Sparkles className="w-4 h-4 text-purple-600" />
                        Affected Life Areas
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {pred.affected_areas.map((area, idx) => (
                          <span key={idx} className="px-3 py-1 bg-purple-100 text-purple-700 rounded-full text-xs font-medium">
                            {area}
                          </span>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Recommendations */}
                  <div className="p-4 bg-blue-50 rounded-lg border border-blue-200">
                    <div className="font-semibold text-blue-800 mb-2 flex items-center gap-2">
                      <Lightbulb className="w-4 h-4" />
                      Recommendations
                    </div>
                    <ul className="space-y-1">
                      {pred.recommendations.map((rec, idx) => (
                        <li key={idx} className="text-sm text-gray-700 flex items-start gap-2">
                          <span className="text-blue-600 font-bold mt-1">{idx + 1}.</span>
                          <span>{rec}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    );
  };

  const renderMonthlyForecasts = () => {
    return (
      <div className="space-y-6">
        {/* Period Overview */}
        <div className="bg-gradient-to-r from-indigo-50 to-purple-50 rounded-lg p-6 border border-indigo-200">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-indigo-600 rounded-lg">
              <Calendar className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-gray-800 mb-2">
                Monthly Forecasts
              </h3>
              <p className="text-gray-700">
                Period: {eventsData.prediction_period.start} to {eventsData.prediction_period.end}
              </p>
            </div>
          </div>
        </div>

        {/* Monthly Forecasts Grid */}
        <div className="grid gap-6">
          {eventsData.monthly_forecasts.map((forecast) => (
            <div
              key={forecast.month}
              className="bg-white border-2 border-gray-200 rounded-lg p-6 hover:shadow-lg transition-shadow"
            >
              {/* Month Header */}
              <div className="flex items-center justify-between mb-4">
                <h4 className="text-2xl font-bold text-gray-800">{forecast.month}</h4>
                <span className={`px-4 py-2 rounded-full text-white font-bold ${getRatingColor(forecast.overall_rating)}`}>
                  {forecast.overall_rating.toUpperCase()}
                </span>
              </div>

              {/* Key Themes */}
              <div className="mb-4">
                <div className="font-semibold text-gray-800 mb-2">Key Themes</div>
                <div className="flex flex-wrap gap-2">
                  {forecast.key_themes.map((theme, idx) => (
                    <span key={idx} className="px-3 py-1 bg-indigo-100 text-indigo-700 rounded-full text-sm font-medium">
                      {theme}
                    </span>
                  ))}
                </div>
              </div>

              {/* Grid Layout */}
              <div className="grid md:grid-cols-2 gap-4 mb-4">
                {/* Opportunities */}
                <div className="p-3 bg-green-50 rounded-lg border border-green-200">
                  <div className="font-semibold text-green-800 mb-2 flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4" />
                    Opportunities
                  </div>
                  <ul className="space-y-1">
                    {forecast.opportunities.map((opp, idx) => (
                      <li key={idx} className="text-sm text-gray-700">• {opp}</li>
                    ))}
                  </ul>
                </div>

                {/* Challenges */}
                <div className="p-3 bg-orange-50 rounded-lg border border-orange-200">
                  <div className="font-semibold text-orange-800 mb-2 flex items-center gap-2">
                    <AlertTriangle className="w-4 h-4" />
                    Challenges
                  </div>
                  <ul className="space-y-1">
                    {forecast.challenges.map((chal, idx) => (
                      <li key={idx} className="text-sm text-gray-700">• {chal}</li>
                    ))}
                  </ul>
                </div>
              </div>

              {/* Dates */}
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <div className="font-semibold text-green-700 mb-1">Best Dates</div>
                  <div className="text-gray-700">{forecast.best_dates.join(', ')}</div>
                </div>
                <div>
                  <div className="font-semibold text-orange-700 mb-1">Caution Dates</div>
                  <div className="text-gray-700">{forecast.caution_dates.join(', ')}</div>
                </div>
              </div>

              {/* Focus Areas */}
              <div className="mt-4 pt-4 border-t border-gray-200">
                <div className="font-semibold text-blue-800 mb-2">Focus Areas</div>
                <div className="flex flex-wrap gap-2">
                  {forecast.focus_areas.map((area, idx) => (
                    <span key={idx} className="px-3 py-1 bg-blue-100 text-blue-700 rounded-lg text-sm">
                      {area}
                    </span>
                  ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    );
  };

  const renderCategories = () => {
    return (
      <div className="space-y-6">
        {/* Category Summaries */}
        <div className="bg-gradient-to-r from-purple-50 to-pink-50 rounded-lg p-6 border border-purple-200">
          <div className="flex items-start gap-4">
            <div className="p-3 bg-purple-600 rounded-lg">
              <TrendingUp className="w-6 h-6 text-white" />
            </div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-gray-800 mb-2">
                Category Analysis
              </h3>
              <p className="text-gray-700">
                Outlook and predictions by life category
              </p>
            </div>
          </div>
        </div>

        {/* Category Cards */}
        <div className="grid md:grid-cols-2 gap-6">
          {Object.entries(eventsData.category_summaries).map(([category, summary]) => {
            const color = getCategoryColor(category);
            return (
              <div
                key={category}
                className={`border-2 rounded-lg p-6 ${getOutlookColor(summary.overall_outlook)}`}
              >
                <div className="flex items-center justify-between mb-4">
                  <div className="flex items-center gap-3">
                    <div className={`p-2 bg-${color}-200 rounded-lg`} style={{ backgroundColor: `var(--${color}-200)` }}>
                      {getCategoryIcon(category)}
                    </div>
                    <h4 className="text-xl font-bold capitalize">{category}</h4>
                  </div>
                  <span className="px-3 py-1 bg-white rounded-full font-semibold text-sm">
                    {summary.number_of_events} Events
                  </span>
                </div>

                <div className="mb-4">
                  <div className="font-semibold mb-2">Overall Outlook</div>
                  <span className={`px-4 py-2 rounded-lg font-bold uppercase text-sm ${getOutlookColor(summary.overall_outlook)}`}>
                    {summary.overall_outlook}
                  </span>
                </div>

                {summary.key_periods.length > 0 && (
                  <div className="mb-4">
                    <div className="font-semibold mb-2">Key Periods</div>
                    <div className="space-y-2">
                      {summary.key_periods.map((period, idx) => (
                        <div key={idx} className="bg-white bg-opacity-50 rounded p-3 text-sm">
                          <div className="font-medium">{period.start} - {period.end}</div>
                          <div className="text-gray-700">{period.description}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                <div className="pt-4 border-t border-current border-opacity-20">
                  <div className="font-semibold mb-2">General Advice</div>
                  <p className="text-sm">{summary.general_advice}</p>
                </div>
              </div>
            );
          })}
        </div>

        {/* Overall Themes */}
        <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
          <h4 className="text-lg font-semibold text-gray-800 mb-4">Overall Themes</h4>
          <div className="space-y-2">
            {eventsData.overall_themes.map((theme, idx) => (
              <div key={idx} className="flex items-start gap-3 p-3 bg-indigo-50 rounded-lg border border-indigo-200">
                <Sparkles className="w-5 h-5 text-indigo-600 flex-shrink-0 mt-0.5" />
                <p className="text-gray-700 font-medium">{theme}</p>
              </div>
            ))}
          </div>
        </div>

        {/* General Guidance */}
        <div className="bg-gradient-to-r from-blue-50 to-cyan-50 rounded-lg p-6 border border-blue-200">
          <div className="flex items-center gap-2 mb-4">
            <Lightbulb className="w-6 h-6 text-blue-600" />
            <h4 className="text-lg font-semibold text-blue-800">General Guidance</h4>
          </div>
          <p className="text-gray-700 leading-relaxed">{eventsData.general_guidance}</p>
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
            onClick={() => setActiveTab('predictions')}
            className={`flex-1 px-6 py-4 font-semibold transition-colors ${
              activeTab === 'predictions'
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <Target className="w-5 h-5" />
              <span>Event Predictions</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('monthly')}
            className={`flex-1 px-6 py-4 font-semibold transition-colors ${
              activeTab === 'monthly'
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <Calendar className="w-5 h-5" />
              <span>Monthly Forecasts</span>
            </div>
          </button>
          <button
            onClick={() => setActiveTab('categories')}
            className={`flex-1 px-6 py-4 font-semibold transition-colors ${
              activeTab === 'categories'
                ? 'bg-indigo-600 text-white'
                : 'bg-gray-50 text-gray-700 hover:bg-gray-100'
            }`}
          >
            <div className="flex items-center justify-center gap-2">
              <TrendingUp className="w-5 h-5" />
              <span>Category Analysis</span>
            </div>
          </button>
        </div>
      </div>

      {/* Tab Content */}
      <div>
        {activeTab === 'predictions' && renderPredictions()}
        {activeTab === 'monthly' && renderMonthlyForecasts()}
        {activeTab === 'categories' && renderCategories()}
      </div>
    </div>
  );
};

export default EventsDisplay;
