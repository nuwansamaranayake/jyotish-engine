import React, { useState } from 'react';
import { Calendar, Sun, TrendingUp, Heart, Briefcase, Activity, DollarSign, ChevronDown, ChevronRight, Star, Clock, Sparkles } from 'lucide-react';

interface VarshaphalProps {
  varshaphalData: any;
}

export const VarshaphalDisplay: React.FC<VarshaphalProps> = ({ varshaphalData }) => {
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['overview']));

  if (!varshaphalData) {
    return null;
  }

  const toggleSection = (section: string) => {
    const newExpanded = new Set(expandedSections);
    if (newExpanded.has(section)) {
      newExpanded.delete(section);
    } else {
      newExpanded.add(section);
    }
    setExpandedSections(newExpanded);
  };

  const { muntha, varshesh, sahams, mudda_dasha, tajika_yogas, quarterly_predictions, career_outlook, relationship_outlook, health_outlook, financial_outlook, tajika_aspects } = varshaphalData;

  return (
    <div className="space-y-6">
      {/* Overview Section */}
      <div className="bg-gradient-to-br from-yellow-50 to-orange-50 dark:from-yellow-900/20 dark:to-orange-900/20 rounded-lg p-6 border border-yellow-200 dark:border-yellow-700">
        <div className="flex items-center gap-2 mb-4">
          <Calendar className="w-6 h-6 text-yellow-600 dark:text-yellow-400" />
          <h3 className="text-xl font-bold text-gray-800 dark:text-gray-200">
            Varshaphal {varshaphalData.year}
          </h3>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Varshesh */}
          {varshesh && (
            <div className="bg-white dark:bg-gray-800 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <Sun className="w-5 h-5 text-orange-500" />
                <div className="text-sm font-semibold text-gray-600 dark:text-gray-400">Varshesh (Year Lord)</div>
              </div>
              <div className="text-2xl font-bold text-orange-600 dark:text-orange-400 mb-2">
                {varshesh.planet}
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                {varshesh.yearly_theme}
              </p>
            </div>
          )}

          {/* Muntha */}
          {muntha && (
            <div className="bg-white dark:bg-gray-800 rounded-lg p-4">
              <div className="flex items-center gap-2 mb-2">
                <TrendingUp className="w-5 h-5 text-blue-500" />
                <div className="text-sm font-semibold text-gray-600 dark:text-gray-400">Muntha</div>
              </div>
              <div className="text-2xl font-bold text-blue-600 dark:text-blue-400 mb-2">
                {muntha.sign} in House {muntha.house_in_annual_chart}
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                Effect: {muntha.effect}
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Life Area Outlooks */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-white dark:bg-gray-800 rounded-lg p-4 border border-gray-200 dark:border-gray-700">
          <div className="flex items-center gap-2 mb-3">
            <Briefcase className="w-5 h-5 text-purple-500" />
            <h4 className="font-semibold text-gray-800 dark:text-gray-200">Career</h4>
          </div>
          <p className="text-sm text-gray-600 dark:text-gray-400">{career_outlook}</p>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg p-4 border border-gray-200 dark:border-gray-700">
          <div className="flex items-center gap-2 mb-3">
            <Heart className="w-5 h-5 text-pink-500" />
            <h4 className="font-semibold text-gray-800 dark:text-gray-200">Relationships</h4>
          </div>
          <p className="text-sm text-gray-600 dark:text-gray-400">{relationship_outlook}</p>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg p-4 border border-gray-200 dark:border-gray-700">
          <div className="flex items-center gap-2 mb-3">
            <Activity className="w-5 h-5 text-green-500" />
            <h4 className="font-semibold text-gray-800 dark:text-gray-200">Health</h4>
          </div>
          <p className="text-sm text-gray-600 dark:text-gray-400">{health_outlook}</p>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg p-4 border border-gray-200 dark:border-gray-700">
          <div className="flex items-center gap-2 mb-3">
            <DollarSign className="w-5 h-5 text-emerald-500" />
            <h4 className="font-semibold text-gray-800 dark:text-gray-200">Finances</h4>
          </div>
          <p className="text-sm text-gray-600 dark:text-gray-400">{financial_outlook}</p>
        </div>
      </div>

      {/* Quarterly Predictions */}
      {quarterly_predictions && (
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
          <button
            onClick={() => toggleSection('quarterly')}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 dark:hover:bg-gray-800/50"
          >
            <h4 className="font-semibold text-gray-800 dark:text-gray-200">Quarterly Predictions</h4>
            {expandedSections.has('quarterly') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
          </button>
          
          {expandedSections.has('quarterly') && (
            <div className="p-4 border-t border-gray-200 dark:border-gray-700 grid grid-cols-1 md:grid-cols-2 gap-4">
              {Object.entries(quarterly_predictions).map(([quarter, predictions]: [string, any]) => (
                <div key={quarter} className="bg-gray-50 dark:bg-gray-800/50 rounded-lg p-3">
                  <div className="font-semibold text-sm text-gray-700 dark:text-gray-300 mb-2">{quarter}</div>
                  <ul className="space-y-1">
                    {predictions.map((prediction: string, idx: number) => (
                      <li key={idx} className="text-sm text-gray-600 dark:text-gray-400 flex items-start gap-2">
                        <span className="text-blue-500 mt-1">•</span>
                        <span>{prediction}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Sahams (Arabic Parts) */}
      {sahams && Object.keys(sahams).length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
          <button
            onClick={() => toggleSection('sahams')}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 dark:hover:bg-gray-800/50"
          >
            <div className="flex items-center gap-2">
              <Star className="w-5 h-5 text-amber-500" />
              <h4 className="font-semibold text-gray-800 dark:text-gray-200">Sahams - Arabic Parts ({Object.keys(sahams).length})</h4>
            </div>
            {expandedSections.has('sahams') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
          </button>
          
          {expandedSections.has('sahams') && (
            <div className="p-4 border-t border-gray-200 dark:border-gray-700 grid grid-cols-1 md:grid-cols-2 gap-4">
              {Object.entries(sahams).map(([key, saham]: [string, any]) => (
                <div key={key} className="bg-amber-50 dark:bg-amber-900/20 rounded-lg p-4 border border-amber-200 dark:border-amber-700">
                  <div className="flex items-center gap-2 mb-2">
                    <Sparkles className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                    <div className="font-semibold text-gray-800 dark:text-gray-200">{saham.name}</div>
                  </div>
                  <div className="grid grid-cols-2 gap-2 text-sm mb-2">
                    <div>
                      <span className="text-gray-600 dark:text-gray-400">Sign:</span>
                      <span className="ml-1 font-medium text-gray-800 dark:text-gray-200">{saham.rashi_name}</span>
                    </div>
                    <div>
                      <span className="text-gray-600 dark:text-gray-400">House:</span>
                      <span className="ml-1 font-medium text-gray-800 dark:text-gray-200">{saham.house}</span>
                    </div>
                  </div>
                  <div className="text-xs text-gray-600 dark:text-gray-400 mb-1">
                    <span className="font-mono">{saham.degrees_in_rashi?.toFixed(2)}° in {saham.rashi_name}</span>
                  </div>
                  <p className="text-sm text-gray-700 dark:text-gray-300 italic">{saham.significance}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Mudda Dasha (Annual Dasha Periods) */}
      {mudda_dasha && mudda_dasha.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
          <button
            onClick={() => toggleSection('mudda')}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 dark:hover:bg-gray-800/50"
          >
            <div className="flex items-center gap-2">
              <Clock className="w-5 h-5 text-indigo-500" />
              <h4 className="font-semibold text-gray-800 dark:text-gray-200">Mudda Dasha - Monthly Periods ({mudda_dasha.length})</h4>
            </div>
            {expandedSections.has('mudda') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
          </button>
          
          {expandedSections.has('mudda') && (
            <div className="p-4 border-t border-gray-200 dark:border-gray-700">
              <div className="overflow-x-auto">
                <table className="w-full">
                  <thead className="bg-gray-50 dark:bg-gray-700">
                    <tr>
                      <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 dark:text-gray-300">Planet</th>
                      <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 dark:text-gray-300">Start Date</th>
                      <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 dark:text-gray-300">End Date</th>
                      <th className="px-4 py-2 text-left text-sm font-semibold text-gray-700 dark:text-gray-300">Duration</th>
                    </tr>
                  </thead>
                  <tbody>
                    {mudda_dasha.map((period: any, idx: number) => {
                      const startDate = new Date(period.start_date);
                      const endDate = new Date(period.end_date);
                      const isActive = new Date() >= startDate && new Date() <= endDate;
                      
                      return (
                        <tr key={idx} className={`border-t border-gray-200 dark:border-gray-700 ${
                          isActive ? 'bg-indigo-50 dark:bg-indigo-900/20' : 'hover:bg-gray-50 dark:hover:bg-gray-800/50'
                        }`}>
                          <td className="px-4 py-3">
                            <span className={`font-semibold ${
                              isActive ? 'text-indigo-700 dark:text-indigo-400' : 'text-gray-800 dark:text-gray-200'
                            }`}>
                              {period.planet}
                              {isActive && <span className="ml-2 text-xs bg-indigo-500 text-white px-2 py-0.5 rounded-full">Active</span>}
                            </span>
                          </td>
                          <td className="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                            {startDate.toLocaleDateString()}
                          </td>
                          <td className="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                            {endDate.toLocaleDateString()}
                          </td>
                          <td className="px-4 py-3 text-sm text-gray-600 dark:text-gray-400">
                            {period.duration_months?.toFixed(1)} months ({period.duration_days} days)
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
              <div className="mt-4 p-3 bg-blue-50 dark:bg-blue-900/20 rounded-lg text-sm text-blue-800 dark:text-blue-300">
                <p><strong>About Mudda Dasha:</strong> These are annual planetary periods that divide the year into sub-periods. Each planet rules a specific timeframe and influences events during its period.</p>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Tajika Aspects */}
      {tajika_aspects && tajika_aspects.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
          <button
            onClick={() => toggleSection('aspects')}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 dark:hover:bg-gray-800/50"
          >
            <h4 className="font-semibold text-gray-800 dark:text-gray-200">Tajika Aspects ({tajika_aspects.length})</h4>
            {expandedSections.has('aspects') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
          </button>
          
          {expandedSections.has('aspects') && (
            <div className="p-4 border-t border-gray-200 dark:border-gray-700">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {tajika_aspects.map((aspect: any, idx: number) => (
                  <div key={idx} className="bg-gray-50 dark:bg-gray-800/50 rounded-lg p-3 border border-gray-200 dark:border-gray-700">
                    <div className="flex items-center justify-between mb-2">
                      <div className="font-semibold text-sm text-gray-800 dark:text-gray-200">
                        {aspect.from_planet} → {aspect.to_planet}
                      </div>
                      <span className="text-xs px-2 py-1 rounded-full bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400">
                        {aspect.aspect_type}
                      </span>
                    </div>
                    <div className="grid grid-cols-2 gap-2 text-xs text-gray-600 dark:text-gray-400">
                      <div>Sep: {aspect.separation_degrees?.toFixed(1)}°</div>
                      <div>Orb: {aspect.orb?.toFixed(1)}°</div>
                      <div>Strength: {(aspect.strength * 100)?.toFixed(0)}%</div>
                      <div>Status: {aspect.is_applying ? 'Applying' : 'Separating'}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Tajika Yogas */}
      {tajika_yogas && tajika_yogas.length > 0 && (
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
          <button
            onClick={() => toggleSection('yogas')}
            className="w-full flex items-center justify-between p-4 hover:bg-gray-50 dark:hover:bg-gray-800/50"
          >
            <h4 className="font-semibold text-gray-800 dark:text-gray-200">Tajika Yogas ({tajika_yogas.length})</h4>
            {expandedSections.has('yogas') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
          </button>
          
          {expandedSections.has('yogas') && (
            <div className="p-4 border-t border-gray-200 dark:border-gray-700 space-y-3">
              {tajika_yogas.map((yoga: any, idx: number) => (
                <div key={idx} className={`rounded-lg p-3 ${
                  yoga.type === 'positive' ? 'bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-700' :
                  'bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-700'
                }`}>
                  <div className="flex items-center justify-between mb-2">
                    <div className="font-semibold text-gray-800 dark:text-gray-200">{yoga.name}</div>
                    <span className={`text-xs px-2 py-1 rounded-full ${
                      yoga.strength === 'strong' ? 'bg-purple-100 dark:bg-purple-900/30 text-purple-700 dark:text-purple-400' :
                      yoga.strength === 'moderate' ? 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-400' :
                      'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400'
                    }`}>
                      {yoga.strength}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 dark:text-gray-400 mb-2">{yoga.description}</p>
                  {yoga.effects && yoga.effects.length > 0 && (
                    <div className="text-xs text-gray-500 dark:text-gray-400">
                      Effects: {yoga.effects.join(', ')}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default VarshaphalDisplay;
