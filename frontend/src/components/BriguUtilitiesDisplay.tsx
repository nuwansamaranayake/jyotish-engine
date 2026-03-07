import React, { useState } from 'react';
import { ChevronDown, ChevronRight, Clock, Link2, TrendingUp } from 'lucide-react';

interface BriguUtilitiesProps {
  briguData: any;
}

export const BriguUtilitiesDisplay: React.FC<BriguUtilitiesProps> = ({ briguData }) => {
  const [expandedChains, setExpandedChains] = useState<Set<string>>(new Set());

  if (!briguData) {
    return null;
  }

  const ageCalc = briguData.age_calculation;
  const planetChains = briguData.planet_chains;

  const toggleChain = (planet: string) => {
    const newExpanded = new Set(expandedChains);
    if (newExpanded.has(planet)) {
      newExpanded.delete(planet);
    } else {
      newExpanded.add(planet);
    }
    setExpandedChains(newExpanded);
  };

  const getPlanetSymbol = (planet: string) => {
    const symbols: { [key: string]: string } = {
      'Sun': '☉', 'Moon': '☽', 'Mars': '♂', 'Mercury': '☿',
      'Jupiter': '♃', 'Venus': '♀', 'Saturn': '♄'
    };
    return symbols[planet] || planet;
  };

  const getRelationshipSymbol = (relationship: string) => {
    const symbols: { [key: string]: string } = {
      'lord': '👑', 'conjunction': '🤝', 'aspect': '👁️', 'exchange': '🔄'
    };
    return symbols[relationship] || '→';
  };

  return (
    <div className="space-y-6">
      {/* Age Calculation Section */}
      {ageCalc && (
        <div className="bg-gradient-to-br from-purple-50 to-blue-50 dark:from-purple-900/20 dark:to-blue-900/20 rounded-lg p-6 border border-purple-200 dark:border-purple-700">
          <div className="flex items-center gap-2 mb-4">
            <Clock className="w-5 h-5 text-purple-600 dark:text-purple-400" />
            <h3 className="text-lg font-semibold text-gray-800 dark:text-gray-200">
              Brigu Age Analysis (BCP Cycles)
            </h3>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="bg-white dark:bg-gray-800 rounded-lg p-4">
              <div className="text-sm text-gray-600 dark:text-gray-400 mb-1">Current Age</div>
              <div className="text-2xl font-bold text-gray-800 dark:text-gray-200">
                {ageCalc.age_string}
              </div>
              <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                {ageCalc.decimal_years} years (decimal)
              </div>
            </div>

            <div className="bg-white dark:bg-gray-800 rounded-lg p-4">
              <div className="text-sm text-gray-600 dark:text-gray-400 mb-1">BCP Cycle</div>
              <div className="text-2xl font-bold text-purple-600 dark:text-purple-400">
                Cycle {ageCalc.current_cycle + 1}, Year {ageCalc.year_in_cycle + 1}
              </div>
              <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                Ruling Planet: {getPlanetSymbol(ageCalc.cycle_planet)} {ageCalc.cycle_planet}
              </div>
            </div>
          </div>

          <div className="mt-4 bg-white dark:bg-gray-800 rounded-lg p-4">
            <div className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              This Year's Themes:
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              {ageCalc.cycle_description}
            </p>
          </div>
        </div>
      )}

      {/* Planet Chains Section */}
      {planetChains && planetChains.planet_chains && (
        <div className="bg-white dark:bg-gray-800 rounded-lg border border-gray-200 dark:border-gray-700">
          <div className="p-6 border-b border-gray-200 dark:border-gray-700">
            <div className="flex items-center gap-2 mb-2">
              <Link2 className="w-5 h-5 text-blue-600 dark:text-blue-400" />
              <h3 className="text-lg font-semibold text-gray-800 dark:text-gray-200">
                Planet Relationship Chains
              </h3>
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Traces planetary influences through lord-occupant, conjunction, and aspect relationships
            </p>
          </div>

          <div className="p-6">
            {/* Summary */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
              <div className="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4">
                <div className="text-sm text-gray-600 dark:text-gray-400 mb-1">Strongest Chain</div>
                <div className="text-lg font-bold text-blue-600 dark:text-blue-400">
                  {getPlanetSymbol(planetChains.strongest_chain.planet)} {planetChains.strongest_chain.planet}
                </div>
                <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  Depth: {planetChains.strongest_chain.depth} links ({planetChains.strongest_chain.strength})
                </div>
              </div>

              <div className="bg-green-50 dark:bg-green-900/20 rounded-lg p-4">
                <div className="text-sm text-gray-600 dark:text-gray-400 mb-1">Most Connected</div>
                <div className="text-lg font-bold text-green-600 dark:text-green-400">
                  {getPlanetSymbol(planetChains.most_connected_planet)} {planetChains.most_connected_planet}
                </div>
                <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                  Hub planet with maximum relationships
                </div>
              </div>
            </div>

            {/* Storytelling Guidance */}
            <div className="bg-gradient-to-r from-amber-50 to-orange-50 dark:from-amber-900/20 dark:to-orange-900/20 rounded-lg p-4 mb-6">
              <div className="flex items-center gap-2 mb-2">
                <TrendingUp className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                <div className="text-sm font-semibold text-gray-700 dark:text-gray-300">
                  Predictive Guidance
                </div>
              </div>
              <p className="text-sm text-gray-600 dark:text-gray-400">
                {planetChains.storytelling_guidance}
              </p>
            </div>

            {/* Individual Planet Chains */}
            <div className="space-y-3">
              {Object.entries(planetChains.planet_chains).map(([planet, chainData]: [string, any]) => (
                <div key={planet} className="border border-gray-200 dark:border-gray-700 rounded-lg overflow-hidden">
                  <button
                    onClick={() => toggleChain(planet)}
                    className="w-full flex items-center justify-between p-4 hover:bg-gray-50 dark:hover:bg-gray-800/50 transition-colors"
                  >
                    <div className="flex items-center gap-3">
                      {expandedChains.has(planet) ? (
                        <ChevronDown className="w-4 h-4 text-gray-400" />
                      ) : (
                        <ChevronRight className="w-4 h-4 text-gray-400" />
                      )}
                      <span className="font-semibold text-gray-800 dark:text-gray-200">
                        {getPlanetSymbol(planet)} {planet}
                      </span>
                      <span className="text-xs px-2 py-1 rounded-full bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400">
                        {chainData.chain_depth} links
                      </span>
                      <span className={`text-xs px-2 py-1 rounded-full ${
                        chainData.chain_strength === 'strong' ? 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-400' :
                        chainData.chain_strength === 'moderate' ? 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-400' :
                        'bg-gray-100 dark:bg-gray-700 text-gray-600 dark:text-gray-400'
                      }`}>
                        {chainData.chain_strength}
                      </span>
                    </div>
                  </button>

                  {expandedChains.has(planet) && (
                    <div className="p-4 bg-gray-50 dark:bg-gray-800/50 border-t border-gray-200 dark:border-gray-700">
                      {/* Chain visualization */}
                      <div className="mb-4">
                        <div className="flex items-center gap-2 flex-wrap">
                          <span className="font-medium text-sm text-gray-700 dark:text-gray-300">
                            {getPlanetSymbol(chainData.start_planet)} {chainData.start_planet}
                          </span>
                          {chainData.chain.map((link: any, idx: number) => (
                            <React.Fragment key={idx}>
                              <div className="flex items-center gap-1 text-xs px-2 py-1 bg-white dark:bg-gray-800 rounded border border-gray-200 dark:border-gray-600">
                                <span title={link.relationship}>{getRelationshipSymbol(link.relationship)}</span>
                                <span className="text-gray-500 dark:text-gray-400">{link.relationship}</span>
                              </div>
                              <span className="font-medium text-sm text-gray-700 dark:text-gray-300">
                                {getPlanetSymbol(link.to_planet)} {link.to_planet}
                              </span>
                            </React.Fragment>
                          ))}
                        </div>
                      </div>

                      {/* Narrative */}
                      <div className="mb-4">
                        <div className="text-xs font-semibold text-gray-600 dark:text-gray-400 mb-1">
                          Story:
                        </div>
                        <p className="text-sm text-gray-700 dark:text-gray-300">
                          {chainData.narrative_summary}
                        </p>
                      </div>

                      {/* Key Themes */}
                      {chainData.key_themes && chainData.key_themes.length > 0 && (
                        <div>
                          <div className="text-xs font-semibold text-gray-600 dark:text-gray-400 mb-2">
                            Key Themes:
                          </div>
                          <div className="flex flex-wrap gap-2">
                            {chainData.key_themes.map((theme: string, idx: number) => (
                              <span
                                key={idx}
                                className="text-xs px-2 py-1 rounded-full bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400"
                              >
                                {theme}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default BriguUtilitiesDisplay;
