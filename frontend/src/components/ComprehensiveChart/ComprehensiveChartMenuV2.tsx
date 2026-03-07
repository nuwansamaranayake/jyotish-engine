/**
 * ComprehensiveChartMenuV2
 * 
 * Refactored version that calls individual REST APIs instead of using comprehensive blob.
 * Each section loads independently with its own loading/error states.
 * This turns the UI into a living integration test suite.
 */

import React, { useState, useEffect } from 'react';
import { Download, BarChart3, Star, Calendar, TrendingUp, Zap, Activity, Clock, AlertTriangle, Heart, Target } from 'lucide-react';
import { useChartSections, type BirthData as HookBirthData } from '../../hooks/useChartSections';
import { comprehensiveAPI } from '../../services/api';
import SectionLoader from '../SectionLoader';
import SectionError from '../SectionError';

// Import display components
import DashaDisplay from '../DashaDisplay';
import AshtakavargaDisplay from '../AshtakavargaDisplay';
import YogaDoshaDisplay from '../YogaDoshaDisplay';
import KPAstrologyDisplay from '../KPAstrologyDisplay';
import NadiAstrologyDisplay from '../NadiAstrologyDisplay';
import AragalaDisplay from '../AragalaDisplay';
import DagdhaLagnaToolDisplay from '../DagdhaLagnaToolDisplay';
import VarshaphalDisplay from '../VarshaphalDisplay';

interface BirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
}

interface ComprehensiveChartMenuV2Props {
  birthData: BirthData;
}

type MenuSection = 'charts' | 'dashas' | 'ashtakavarga' | 'yogas' | 'transits' | 'events' | 'kp' | 'nadi' | 'aragala' | 'dagdha' | 'varshaphal';

export const ComprehensiveChartMenuV2: React.FC<ComprehensiveChartMenuV2Props> = ({ birthData }) => {
  const { sections, generateAll, retrySection, reset } = useChartSections();
  const [activeSection, setActiveSection] = useState<MenuSection>('charts');
  const [downloadingJSON, setDownloadingJSON] = useState(false);
  const [initialLoadComplete, setInitialLoadComplete] = useState(false);

  // Generate all sections on mount and when birthData changes
  useEffect(() => {
    const hookBirthData: HookBirthData = {
      name: birthData.name,
      birth_datetime: birthData.birth_datetime,
      latitude: birthData.latitude,
      longitude: birthData.longitude,
      location_name: birthData.location_name,
      timezone: birthData.timezone,
      ayanamsa_type: birthData.ayanamsa_type,
    };

    generateAll(hookBirthData).then(() => {
      setInitialLoadComplete(true);
    });

    return () => reset();
  }, [birthData]);

  // Download comprehensive chart (v2.1 format only)
  const downloadJSON = async () => {
    setDownloadingJSON(true);
    try {
      const response = await comprehensiveAPI.generate(birthData);
      const dataToDownload = (response as any)._originalV21 || response;
      const jsonString = JSON.stringify(dataToDownload, null, 2);
      
      const schemaVersion = dataToDownload.meta?.schema_version || 'v1';
      const versionSuffix = schemaVersion === '2.1' ? '_v2.1' : '';
      
      const blob = new Blob([jsonString], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `vedic_comprehensive_chart${versionSuffix}_${birthData.name.replace(/\s+/g, '_').toLowerCase()}_${new Date().toISOString().split('T')[0]}.json`;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      URL.revokeObjectURL(url);
    } catch (err) {
      console.error('Download failed:', err);
      alert('Failed to download comprehensive chart JSON');
    } finally {
      setDownloadingJSON(false);
    }
  };

  const getMenuIcon = (section: MenuSection) => {
    const icons = {
      charts: <Star className="w-5 h-5" />,
      dashas: <Clock className="w-5 h-5" />,
      ashtakavarga: <BarChart3 className="w-5 h-5" />,
      yogas: <Zap className="w-5 h-5" />,
      transits: <Activity className="w-5 h-5" />,
      events: <Calendar className="w-5 h-5" />,
      kp: <Target className="w-5 h-5" />,
      nadi: <Star className="w-5 h-5" />,
      aragala: <Zap className="w-5 h-5" />,
      dagdha: <AlertTriangle className="w-5 h-5" />,
      varshaphal: <Calendar className="w-5 h-5" />,
    };
    return icons[section];
  };

  const renderSectionContent = () => {
    const hookBirthData: HookBirthData = {
      name: birthData.name,
      birth_datetime: birthData.birth_datetime,
      latitude: birthData.latitude,
      longitude: birthData.longitude,
      location_name: birthData.location_name,
      timezone: birthData.timezone,
      ayanamsa_type: birthData.ayanamsa_type,
    };

    switch (activeSection) {
      case 'charts':
        return renderChartsSection();
      
      case 'dashas':
        return renderDashasSection(hookBirthData);
      
      case 'ashtakavarga':
        return renderAshtakavargaSection(hookBirthData);
      
      case 'yogas':
        return renderYogasSection(hookBirthData);
      
      case 'transits':
        return renderTransitsSection();
      
      case 'events':
        return renderEventsSection();
      
      case 'kp':
        return renderKPSection(hookBirthData);
      
      case 'nadi':
        return renderNadiSection(hookBirthData);
      
      case 'aragala':
        return renderAragalaSection(hookBirthData);
      
      case 'dagdha':
        return renderDagdhaSection(hookBirthData);
      
      case 'varshaphal':
        return renderVarshaphalSection(hookBirthData);
      
      default:
        return <div className="p-4">Section not implemented yet</div>;
    }
  };

  const renderChartsSection = () => {
    const { basicChart, divisionalCharts } = sections;

    if (basicChart.loading || divisionalCharts.loading) {
      return <SectionLoader sectionName="Charts" message="Calculating planetary positions and divisional charts..." />;
    }

    if (basicChart.error) {
      return <SectionError sectionName="Charts" error={basicChart.error} />;
    }

    if (!basicChart.data) {
      return <div className="p-4 text-gray-500">No chart data available</div>;
    }

    // Display basic chart info
    return (
      <div className="p-6">
        <h2 className="text-2xl font-bold mb-4">Birth Chart (D1)</h2>
        
        <div className="grid grid-cols-2 gap-4 mb-6">
          <div className="bg-blue-50 p-4 rounded-lg">
            <h3 className="font-semibold text-blue-900 mb-2">Ascendant</h3>
            <p className="text-2xl font-bold text-blue-700">
              {basicChart.data.ascendant?.sign || 'N/A'}
            </p>
            <p className="text-sm text-blue-600">
              {basicChart.data.ascendant?.longitude.toFixed(2)}°
            </p>
          </div>
          
          <div className="bg-green-50 p-4 rounded-lg">
            <h3 className="font-semibold text-green-900 mb-2">Planets</h3>
            <p className="text-2xl font-bold text-green-700">
              {basicChart.data.planets?.length || 0}
            </p>
            <p className="text-sm text-green-600">planetary positions</p>
          </div>
        </div>

        {basicChart.data.planets && (
          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-3">Planetary Positions</h3>
            <div className="bg-white border border-gray-200 rounded-lg overflow-hidden">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-700 uppercase">Planet</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-700 uppercase">Sign</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-700 uppercase">House</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-700 uppercase">Longitude</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-gray-700 uppercase">Nakshatra</th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {basicChart.data.planets.map((planet: any, idx: number) => (
                    <tr key={idx} className={idx % 2 === 0 ? 'bg-gray-50' : 'bg-white'}>
                      <td className="px-4 py-2 text-sm font-medium text-gray-900">
                        {planet.planet}
                        {planet.is_retrograde && <span className="ml-1 text-red-600">(R)</span>}
                      </td>
                      <td className="px-4 py-2 text-sm text-gray-700">{planet.sign}</td>
                      <td className="px-4 py-2 text-sm text-gray-700">{planet.house}</td>
                      <td className="px-4 py-2 text-sm text-gray-700">{planet.longitude.toFixed(2)}°</td>
                      <td className="px-4 py-2 text-sm text-gray-700">
                        {planet.nakshatra?.name} ({planet.nakshatra?.pada})
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {divisionalCharts.data && (
          <div>
            <h3 className="text-lg font-semibold mb-3">Divisional Charts Available</h3>
            <div className="grid grid-cols-3 gap-2">
              {Object.keys(divisionalCharts.data.charts || {}).map((chartKey) => (
                <div key={chartKey} className="p-2 bg-gray-100 rounded text-center text-sm">
                  {chartKey.toUpperCase()}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    );
  };

  const renderDashasSection = (hookBirthData: HookBirthData) => {
    const { vimshottariDasha } = sections;

    if (vimshottariDasha.loading) {
      return <SectionLoader sectionName="Dashas" message="Calculating Vimshottari Dasha periods..." />;
    }

    if (vimshottariDasha.error) {
      return <SectionError 
        sectionName="Dashas" 
        error={vimshottariDasha.error}
        onRetry={() => retrySection('vimshottariDasha', hookBirthData)}
      />;
    }

    if (vimshottariDasha.data) {
      return <DashaDisplay dashaData={vimshottariDasha.data} />;
    }

    return <div className="p-4 text-gray-500">No dasha data available</div>;
  };

  const renderAshtakavargaSection = (hookBirthData: HookBirthData) => {
    const { ashtakavarga } = sections;

    if (ashtakavarga.loading) {
      return <SectionLoader sectionName="Ashtakavarga" message="Calculating benefic points..." />;
    }

    if (ashtakavarga.error) {
      return <SectionError 
        sectionName="Ashtakavarga" 
        error={ashtakavarga.error}
        onRetry={() => retrySection('ashtakavarga', hookBirthData)}
      />;
    }

    if (ashtakavarga.data) {
      return <AshtakavargaDisplay ashtakavargaData={ashtakavarga.data} />;
    }

    return <div className="p-4 text-gray-500">No ashtakavarga data available</div>;
  };

  const renderYogasSection = (hookBirthData: HookBirthData) => {
    const { yogas } = sections;

    if (yogas.loading) {
      return <SectionLoader sectionName="Yogas" message="Detecting planetary combinations..." />;
    }

    if (yogas.error) {
      return <SectionError 
        sectionName="Yogas" 
        error={yogas.error}
        onRetry={() => retrySection('yogas', hookBirthData)}
      />;
    }

    if (yogas.data) {
      return <YogaDoshaDisplay yogas={yogas.data} />;
    }

    return <div className="p-4 text-gray-500">No yoga data available</div>;
  };

  const renderTransitsSection = () => {
    const { transits, futureTransits } = sections;

    if (transits.loading || futureTransits.loading) {
      return <SectionLoader sectionName="Transits" message="Analyzing current and future transits..." />;
    }

    if (transits.error) {
      return <SectionError sectionName="Transits" error={transits.error} />;
    }

    // Render transits if available
    return (
      <div className="p-6">
        <h2 className="text-2xl font-bold mb-4">Transit Analysis</h2>
        {transits.data && (
          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-2">Current Transits</h3>
            <p className="text-gray-600">Transit date: {transits.data.transit_date}</p>
            {/* Add more transit details here */}
          </div>
        )}
        {futureTransits.data && (
          <div>
            <h3 className="text-lg font-semibold mb-2">Future Predictions</h3>
            <p className="text-gray-600">Predictions: {futureTransits.data.predictions?.length || 0}</p>
          </div>
        )}
      </div>
    );
  };

  const renderEventsSection = () => {
    const { events } = sections;

    if (events.loading) {
      return <SectionLoader sectionName="Events" message="Predicting significant events..." />;
    }

    if (events.error) {
      return <SectionError sectionName="Events" error={events.error} />;
    }

    return (
      <div className="p-6">
        <h2 className="text-2xl font-bold mb-4">Event Predictions</h2>
        {events.data && (
          <div>
            <p>Predictions: {events.data.predictions?.length || 0}</p>
            <p>Favorable periods: {events.data.favorable_periods?.length || 0}</p>
          </div>
        )}
      </div>
    );
  };

  const renderKPSection = (hookBirthData: HookBirthData) => {
    const { kp } = sections;

    if (kp.loading) {
      return <SectionLoader sectionName="KP Astrology" message="Calculating KP system analysis..." />;
    }

    if (kp.error) {
      return <SectionError 
        sectionName="KP Astrology" 
        error={kp.error}
        onRetry={() => retrySection('kp', hookBirthData)}
      />;
    }

    if (kp.data) {
      return <KPAstrologyDisplay kpData={kp.data} />;
    }

    return <div className="p-4 text-gray-500">No KP data available</div>;
  };

  const renderNadiSection = (hookBirthData: HookBirthData) => {
    return (
      <NadiAstrologyDisplay 
        sections={sections}
        onRetry={(sectionKey) => retrySection(sectionKey, hookBirthData)}
      />
    );
  };

  const renderAragalaSection = (hookBirthData: HookBirthData) => {
    const { aragala } = sections;

    if (aragala.loading) {
      return <SectionLoader sectionName="Aragala" message="Analyzing obstructions and interventions..." />;
    }

    if (aragala.error) {
      return <SectionError 
        sectionName="Aragala" 
        error={aragala.error}
        onRetry={() => retrySection('aragala', hookBirthData)}
      />;
    }

    if (aragala.data) {
      return <AragalaDisplay aragalaData={aragala.data} />;
    }

    return <div className="p-4 text-gray-500">No Aragala data available</div>;
  };

  const renderDagdhaSection = (hookBirthData: HookBirthData) => {
    const { dagdha } = sections;

    if (dagdha.loading) {
      return <SectionLoader sectionName="Dagdha Lagna" message="Checking Dagdha Lagna status..." />;
    }

    if (dagdha.error) {
      return <SectionError 
        sectionName="Dagdha Lagna" 
        error={dagdha.error}
        onRetry={() => retrySection('dagdha', hookBirthData)}
      />;
    }

    if (dagdha.data) {
      return <DagdhaLagnaToolDisplay dagdhaData={dagdha.data} />;
    }

    return <div className="p-4 text-gray-500">No Dagdha Lagna data available</div>;
  };

  const renderVarshaphalSection = (hookBirthData: HookBirthData) => {
    const { varshaphal } = sections;

    if (varshaphal.loading) {
      return <SectionLoader sectionName="Varshaphal" message="Calculating annual predictions..." />;
    }

    if (varshaphal.error) {
      return <SectionError 
        sectionName="Varshaphal" 
        error={varshaphal.error}
        onRetry={() => retrySection('varshaphal', hookBirthData)}
      />;
    }

    if (varshaphal.data) {
      return <VarshaphalDisplay varshaphalData={varshaphal.data} />;
    }

    return <div className="p-4 text-gray-500">No Varshaphal data available</div>;
  };

  const getSectionStatusIcon = (section: MenuSection) => {
    // Determine which section states to check based on menu section
    let isLoading = false;
    let hasError = false;
    let hasData = false;

    switch (section) {
      case 'charts':
        isLoading = sections.basicChart.loading || sections.divisionalCharts.loading;
        hasError = !!sections.basicChart.error || !!sections.divisionalCharts.error;
        hasData = !!sections.basicChart.data || !!sections.divisionalCharts.data;
        break;
      case 'dashas':
        isLoading = sections.vimshottariDasha.loading;
        hasError = !!sections.vimshottariDasha.error;
        hasData = !!sections.vimshottariDasha.data;
        break;
      case 'ashtakavarga':
        isLoading = sections.ashtakavarga.loading;
        hasError = !!sections.ashtakavarga.error;
        hasData = !!sections.ashtakavarga.data;
        break;
      case 'yogas':
        isLoading = sections.yogas.loading;
        hasError = !!sections.yogas.error;
        hasData = !!sections.yogas.data;
        break;
      case 'transits':
        isLoading = sections.transits.loading || sections.futureTransits.loading;
        hasError = !!sections.transits.error || !!sections.futureTransits.error;
        hasData = !!sections.transits.data || !!sections.futureTransits.data;
        break;
      case 'events':
        isLoading = sections.events.loading;
        hasError = !!sections.events.error;
        hasData = !!sections.events.data;
        break;
      case 'kp':
        isLoading = sections.kp.loading;
        hasError = !!sections.kp.error;
        hasData = !!sections.kp.data;
        break;
      case 'nadi':
        isLoading = sections.nadiAnalyze.loading;
        hasError = !!sections.nadiAnalyze.error;
        hasData = !!sections.nadiAnalyze.data;
        break;
      case 'aragala':
        isLoading = sections.aragala.loading;
        hasError = !!sections.aragala.error;
        hasData = !!sections.aragala.data;
        break;
      case 'dagdha':
        isLoading = sections.dagdha.loading;
        hasError = !!sections.dagdha.error;
        hasData = !!sections.dagdha.data;
        break;
      case 'varshaphal':
        isLoading = sections.varshaphal.loading;
        hasError = !!sections.varshaphal.error;
        hasData = !!sections.varshaphal.data;
        break;
    }

    if (isLoading) {
      return <span className="ml-2 animate-spin">⏳</span>;
    }
    if (hasError) {
      return <span className="ml-2 text-red-600">⚠️</span>;
    }
    if (hasData) {
      return <span className="ml-2 text-green-600">✓</span>;
    }
    return null;
  };

  return (
    <div className="bg-white rounded-lg shadow-lg">
      {/* Header */}
      <div className="border-b border-gray-200 p-4 flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-gray-800">{birthData.name}</h2>
          <p className="text-sm text-gray-500">
            {new Date(birthData.birth_datetime).toLocaleString()} • {birthData.location_name}
          </p>
        </div>
        <button
          onClick={downloadJSON}
          disabled={downloadingJSON}
          className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:bg-gray-400"
        >
          <Download className="w-4 h-4" />
          {downloadingJSON ? 'Downloading...' : 'Download v2.1 JSON'}
        </button>
      </div>

      {/* Menu and Content */}
      <div className="flex">
        {/* Sidebar Menu */}
        <div className="w-64 border-r border-gray-200 p-4">
          <nav className="space-y-1">
            {(['charts', 'dashas', 'ashtakavarga', 'yogas', 'transits', 'events', 'kp', 'nadi', 'aragala', 'dagdha', 'varshaphal'] as MenuSection[]).map((section) => (
              <button
                key={section}
                onClick={() => setActiveSection(section)}
                className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-left transition-colors ${
                  activeSection === section
                    ? 'bg-blue-100 text-blue-900 font-medium'
                    : 'text-gray-700 hover:bg-gray-100'
                }`}
              >
                {getMenuIcon(section)}
                <span className="capitalize flex-1">{section}</span>
                {getSectionStatusIcon(section)}
              </button>
            ))}
          </nav>
        </div>

        {/* Content Area */}
        <div className="flex-1 min-h-[600px]">
          {renderSectionContent()}
        </div>
      </div>
    </div>
  );
};

export default ComprehensiveChartMenuV2;
