import React, { useState, useEffect } from 'react';
import { Download, FileJson, ChevronDown, ChevronRight, BarChart3, Star, Calendar, TrendingUp, Zap, Activity, Clock, AlertTriangle, Heart, Target } from 'lucide-react';
import api, { comprehensiveAPI } from '../../services/api';
import KarakamshaDisplay from '../KarakamshaDisplay';
import DashaDisplay from '../DashaDisplay';
import AshtakavargaDisplay from '../AshtakavargaDisplay';
import TransitsDisplay from '../TransitsDisplay';
import EventsDisplay from '../EventsDisplay';
import YogaDoshaDisplay from '../YogaDoshaDisplay';
import KundaliMatching from '../KundaliMatching';
import KPAstrologyDisplay from '../KPAstrologyDisplay';
import NadiAstrologyDisplay from '../NadiAstrologyDisplay';
import BhavaChartDisplay from '../BhavaChartDisplay';
import MrityuBhagaDisplay from '../MrityuBhagaDisplay';
import VarshaphalDisplay from '../VarshaphalDisplay';
import BriguUtilitiesDisplay from '../BriguUtilitiesDisplay';
import AragalaDisplay from '../AragalaDisplay';
import DagdhaLagnaToolDisplay from '../DagdhaLagnaToolDisplay';

interface BirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
}

interface ComprehensiveChartMenuProps {
  birthData: BirthData;
}

interface NakshatraInfo {
  number: number;
  name: string;
  pada: number;
}

interface PlanetInChart {
  planet: string;
  longitude: number;
  longitude_in_rashi: number;
  sign: string;
  house: number;
  nakshatra: NakshatraInfo;
  is_retrograde: boolean;
  dignity: string;
}

interface Chart {
  type: string;
  description: string;
  planets: PlanetInChart[];
  houses: any[];
  ascendant: number;
  ascendant_sign: string;
}

interface ComprehensiveChartData {
  metadata: {
    name: string;
    birth: {
      date: string;
      time: string;
      timezone: string;
      location_text: string;
    };
    calculated_on: string;
    ayanamsha: string;
    software: string;
  };
  charts: {
    d1_lagna: Chart;
    d3_drekkana?: Chart;
    d9_navamsa: Chart;
    d10_dasamsa: Chart;
    karakamsha?: any;
    other_vargas?: { [key: string]: Chart };
  };
  panchanga: any;
  shadbala: any;
  ashtakavarga: any;
  dasha: any;
  yogas: any[];
  transits: any[];
  event_triggers: any[];
  ai_guidance: string[];
  kp_astrology?: any;  // KP astrology analysis
  nadi_astrology?: any;  // Nadi astrology analysis
}

type MenuSection = 'charts' | 'dashas' | 'ashtakavarga' | 'shadbala' | 'yogas' | 'doshas' | 'matching' | 'transits' | 'events' | 'kp' | 'nadi' | 'bhava' | 'mrityu' | 'aragala' | 'dagdha' | 'varshaphal' | 'brigu';
type ChartType = 'd1' | 'd3' | 'd9' | 'd10' | 'd7' | 'd12' | 'd16' | 'd20' | 'd24' | 'd27' | 'd30' | 'd60' | 'karakamsha';
type DashaType = 'vimshottari' | 'chara' | 'yogini';

export const ComprehensiveChartMenu: React.FC<ComprehensiveChartMenuProps> = ({ birthData }) => {
  const [chartData, setChartData] = useState<ComprehensiveChartData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [downloadingJSON, setDownloadingJSON] = useState(false);
  
  // Separate state for transits and events
  const [transitsData, setTransitsData] = useState<any>(null);
  const [futureTransitsData, setFutureTransitsData] = useState<any>(null);
  const [eventsData, setEventsData] = useState<any>(null);
  const [transitsLoading, setTransitsLoading] = useState(false);
  const [eventsLoading, setEventsLoading] = useState(false);
  const [transitsError, setTransitsError] = useState<string | null>(null);
  const [eventsError, setEventsError] = useState<string | null>(null);
  
  // Menu state
  const [activeSection, setActiveSection] = useState<MenuSection>('charts');
  const [activeChart, setActiveChart] = useState<ChartType>('d1');
  const [activeDasha, setActiveDasha] = useState<DashaType>('vimshottari');

  useEffect(() => {
    generateChart();
  }, [birthData]);

  // Fetch transits when transits section is activated
  useEffect(() => {
    if (activeSection === 'transits' && !transitsData && !transitsLoading) {
      fetchTransits();
    }
  }, [activeSection]);

  // Fetch events when events section is activated
  useEffect(() => {
    if (activeSection === 'events' && !eventsData && !eventsLoading) {
      fetchEvents();
    }
  }, [activeSection]);

  const generateChart = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const data = await comprehensiveAPI.generate(birthData);
      console.log('📊 Menu: Comprehensive Chart Response:', data);
      console.log('🎯 Menu: Karakamsha in response?', data.charts?.karakamsha ? 'YES' : 'NO');
      if (data.charts?.karakamsha) {
        console.log('🎯 Menu: Karakamsha Atmakaraka:', data.charts.karakamsha.atmakaraka?.planet);
      }
      console.log('🔮 Menu: KP Astrology in response?', data.kp_astrology ? 'YES' : 'NO');
      console.log('🔮 Menu: Nadi Astrology in response?', data.nadi_astrology ? 'YES' : 'NO');
      setChartData(data);
    } catch (err: any) {
      console.error('❌ Menu: Chart generation error:', err);
      setError(err.response?.data?.detail || 'Failed to generate comprehensive chart');
    } finally {
      setLoading(false);
    }
  };

  const fetchTransits = async () => {
    setTransitsLoading(true);
    setTransitsError(null);
    
    try {
      // Parse birth datetime
      const birthDatetime = new Date(birthData.birth_datetime);
      const birthDate = birthDatetime.toISOString().split('T')[0];
      const birthTime = birthDatetime.toTimeString().slice(0, 5);
      
      // Get current date and time for transit
      const now = new Date();
      const transitDate = now.toISOString().split('T')[0];
      const transitTime = now.toTimeString().slice(0, 5);
      
      // Calculate 6 months from now for future transits
      const sixMonthsLater = new Date(now.getTime() + 180 * 24 * 60 * 60 * 1000);
      const futureDate = sixMonthsLater.toISOString().split('T')[0];
      
      // Fetch current transits
      const currentRequestData = {
        birth_date: birthDate,
        birth_time: birthTime,
        birth_lat: birthData.latitude,
        birth_lon: birthData.longitude,
        timezone: birthData.timezone,
        transit_date: transitDate,
        transit_time: transitTime
      };
      
      console.log('🌟 Fetching current transits with:', currentRequestData);
      const currentResponse = await api.post('/transits/current', currentRequestData);
      console.log('🌟 Current transits response:', currentResponse.data);
      setTransitsData(currentResponse.data);
      
      // Fetch future transits (next 6 months) using the new dynamic API
      const futureRequestData = {
        birth_date: birthDate,
        birth_time: birthTime,
        birth_lat: birthData.latitude,
        birth_lon: birthData.longitude,
        start_date: transitDate,
        end_date: futureDate,
        ayanamsha: birthData.ayanamsa_type || 'Lahiri'
      };
      
      console.log('🔮 Fetching future transits with:', futureRequestData);
      const futureResponse = await api.post('/transits/future', futureRequestData);
      console.log('🔮 Future transits response:', futureResponse.data);
      setFutureTransitsData(futureResponse.data);
      
    } catch (err: any) {
      console.error('❌ Transits fetch error:', err);
      setTransitsError(err.response?.data?.detail || 'Failed to fetch transit data');
    } finally {
      setTransitsLoading(false);
    }
  };

  const fetchEvents = async () => {
    setEventsLoading(true);
    setEventsError(null);
    
    try {
      // Parse birth datetime
      const birthDatetime = new Date(birthData.birth_datetime);
      const birthDate = birthDatetime.toISOString().split('T')[0];
      const birthTime = birthDatetime.toTimeString().slice(0, 5);
      
      // Get date range for events (current date to 3 months ahead)
      const now = new Date();
      const startDate = now.toISOString().split('T')[0];
      const endDate = new Date(now.getTime() + 90 * 24 * 60 * 60 * 1000).toISOString().split('T')[0];
      
      const requestData = {
        birth_date: birthDate,
        birth_time: birthTime,
        birth_lat: birthData.latitude,
        birth_lon: birthData.longitude,
        timezone: birthData.timezone,
        start_date: startDate,
        end_date: endDate
      };
      
      console.log('📅 Fetching events with:', requestData);
      const response = await api.post('/events/predict', requestData);
      console.log('📅 Events response:', response.data);
      setEventsData(response.data);
    } catch (err: any) {
      console.error('❌ Events fetch error:', err);
      setEventsError(err.response?.data?.detail || 'Failed to fetch event predictions');
    } finally {
      setEventsLoading(false);
    }
  };

  const downloadJSON = async () => {
    if (!chartData) return;

    setDownloadingJSON(true);
    try {
      // Get the full chart data (already in memory)
      const jsonString = JSON.stringify(chartData, null, 2);
      
      const blob = new Blob([jsonString], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `vedic_comprehensive_chart_${chartData.metadata.name.replace(/\\s+/g, '_').toLowerCase()}_${new Date().toISOString().split('T')[0]}.json`;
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
      shadbala: <TrendingUp className="w-5 h-5" />,
      yogas: <Zap className="w-5 h-5" />,
      doshas: <AlertTriangle className="w-5 h-5" />,
      matching: <Heart className="w-5 h-5" />,
      transits: <Activity className="w-5 h-5" />,
      events: <Calendar className="w-5 h-5" />,
      kp: <Target className="w-5 h-5" />,
      nadi: <Star className="w-5 h-5" />,
      bhava: <Star className="w-5 h-5" />,
      mrityu: <AlertTriangle className="w-5 h-5" />,
      aragala: <Zap className="w-5 h-5" />,
      dagdha: <AlertTriangle className="w-5 h-5" />,
      varshaphal: <Calendar className="w-5 h-5" />,
      brigu: <Target className="w-5 h-5" />
    };
    return icons[section];
  };

  const getChartName = (chartType: ChartType) => {
    const names: {[key in ChartType]: string} = {
      d1: 'D1 - Rashi (Birth Chart)',
      d3: 'D3 - Drekkana (Siblings)',
      d9: 'D9 - Navamsa (Marriage)',
      d10: 'D10 - Dasamsa (Career)',
      d7: 'D7 - Saptamsa (Children)',
      d12: 'D12 - Dwadasamsa (Parents)',
      d16: 'D16 - Shodasamsa (Vehicles)',
      d20: 'D20 - Vimshamsa (Spirituality)',
      d24: 'D24 - Chaturvimshamsa (Education)',
      d27: 'D27 - Nakshatramsa (Strengths)',
      d30: 'D30 - Trimsamsa (Misfortunes)',
      d60: 'D60 - Shashtiamsa (Master Chart)',
      karakamsha: 'Karakamsha (Soul\'s Purpose)'
    };
    return names[chartType];
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-96">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Generating comprehensive chart...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6">
        <h3 className="text-red-800 font-semibold mb-2">Error</h3>
        <p className="text-red-600">{error}</p>
        <button
          onClick={generateChart}
          className="mt-4 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
        >
          Retry
        </button>
      </div>
    );
  }

  if (!chartData) return null;

  const renderChartContent = () => {
    if (activeSection !== 'charts') return null;

    // Special handling for Karakamsha
    if (activeChart === 'karakamsha') {
      const karakamshaData = chartData.charts.karakamsha;
      
      console.log('🎯 Rendering Karakamsha:', karakamshaData);
      
      if (!karakamshaData) {
        return (
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
            <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Karakamsha Chart Not Available</h3>
            <p className="text-yellow-700">The backend did not return Karakamsha data for this chart.</p>
          </div>
        );
      }
      
      // Render Karakamsha using the dedicated component
      try {
        return <KarakamshaDisplay karakamshaData={karakamshaData} />;
      } catch (error) {
        console.error('Error rendering Karakamsha:', error);
        return (
          <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
            <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Karakamsha</h3>
            <p className="text-red-700">{String(error)}</p>
          </div>
        );
      }
    }

    const getChartData = () => {
      switch (activeChart) {
        case 'd1': return chartData.charts.d1_lagna;
        case 'd3': return chartData.charts.d3_drekkana;
        case 'd9': return chartData.charts.d9_navamsa;
        case 'd10': return chartData.charts.d10_dasamsa;
        case 'd7': return (chartData.charts as any).d7_saptamsa;
        case 'd12': return (chartData.charts as any).d12_dwadasamsa;
        case 'd16': return (chartData.charts as any).d16_shodasamsa;
        case 'd20': return (chartData.charts as any).d20_vimshamsa;
        case 'd24': return (chartData.charts as any).d24_chaturvimshamsa;
        case 'd27': return (chartData.charts as any).d27_nakshatramsa;
        case 'd30': return (chartData.charts as any).d30_trimsamsa;
        case 'd60': return (chartData.charts as any).d60_shashtiamsa;
        default:
          // Fallback to other_vargas if available
          const vargaKey = `d${activeChart.substring(1)}`;
          return chartData.charts.other_vargas?.[vargaKey];
      }
    };

    const chart = getChartData();
    if (!chart) return <div className="text-gray-500">Chart not available</div>;

    return (
      <div className="w-full space-y-8 flex flex-col items-center">
        {/* Chart Header */}
        <div className="w-full max-w-4xl bg-gradient-to-r from-indigo-600 to-purple-600 rounded-lg shadow-lg p-6 text-center text-white">
          <h3 className="text-2xl font-bold mb-2">{getChartName(activeChart)}</h3>
          <p className="text-indigo-100 mb-3 text-sm">{chart.description}</p>
          <div className="inline-block bg-white bg-opacity-20 px-4 py-2 rounded-lg">
            <span className="font-semibold">Ascendant:</span> {chart.ascendant.toFixed(2)}° {chart.ascendant_sign}
          </div>
        </div>

        {/* Centered Planetary Positions Table - Cosmic Insights Style */}
        <div className="w-full max-w-4xl bg-white rounded-lg shadow-xl overflow-hidden">
          <div className="bg-indigo-600 p-4">
            <h4 className="font-bold text-white text-center text-lg">Planetary Positions</h4>
          </div>
          <div className="overflow-x-auto p-6">
            <table style={{
              width: '100%',
              borderCollapse: 'collapse',
              border: '2px solid #4f46e5'
            }}>
              <thead>
                <tr style={{ backgroundColor: '#6366f1' }}>
                  <th style={{
                    padding: '12px 16px',
                    textAlign: 'left',
                    fontWeight: '600',
                    color: 'white',
                    border: '1px solid #4f46e5',
                    fontSize: '14px'
                  }}>Planets</th>
                  <th style={{
                    padding: '12px 16px',
                    textAlign: 'center',
                    fontWeight: '600',
                    color: 'white',
                    border: '1px solid #4f46e5',
                    fontSize: '14px'
                  }}>House</th>
                  <th style={{
                    padding: '12px 16px',
                    textAlign: 'left',
                    fontWeight: '600',
                    color: 'white',
                    border: '1px solid #4f46e5',
                    fontSize: '14px'
                  }}>Rashi / Sign</th>
                  <th style={{
                    padding: '12px 16px',
                    textAlign: 'center',
                    fontWeight: '600',
                    color: 'white',
                    border: '1px solid #4f46e5',
                    fontSize: '14px'
                  }}>Degree</th>
                  <th style={{
                    padding: '12px 16px',
                    textAlign: 'left',
                    fontWeight: '600',
                    color: 'white',
                    border: '1px solid #4f46e5',
                    fontSize: '14px'
                  }}>Nakshatra / Pada</th>
                  <th style={{
                    padding: '12px 16px',
                    textAlign: 'left',
                    fontWeight: '600',
                    color: 'white',
                    border: '1px solid #4f46e5',
                    fontSize: '14px'
                  }}>Dignity</th>
                </tr>
              </thead>
              <tbody>
                  {/* Render all planets including Ascendant */}
                  {chart.planets
                    .sort((a, b) => {
                      // Ascendant first, then traditional planetary order
                      if (a.planet === 'Ascendant') return -1;
                      if (b.planet === 'Ascendant') return 1;
                      const order = ['Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'];
                      return order.indexOf(a.planet) - order.indexOf(b.planet);
                    })
                    .map((planet, index) => {
                    const getSymbol = (planetName: string) => {
                      const symbols: { [key: string]: string } = {
                        'Sun': '☉', 'Moon': '☽', 'Mars': '♂', 'Mercury': '☿', 
                        'Jupiter': '♃', 'Venus': '♀', 'Saturn': '♄', 
                        'Rahu': '☊', 'Ketu': '☋', 'Ascendant': '⬆'
                      };
                      return symbols[planetName] || '⭐';
                    };

                    const formatDegrees = (degrees: number) => {
                      const deg = Math.floor(degrees);
                      const min = Math.floor((degrees - deg) * 60);
                      return `${deg}° ${min}'`;
                    };
                    
                    const isAscendant = planet.planet === 'Ascendant';

                    return (
                      <tr key={index} className={`hover:bg-gray-50 transition-colors ${isAscendant ? 'bg-blue-50' : ''}`}>
                        <td style={{
                          padding: '12px 16px',
                          border: '1px solid #d1d5db'
                        }}>
                          <div className="flex items-center">
                            <span className="text-lg mr-2">{getSymbol(planet.planet)}</span>
                            <span className={isAscendant ? 'font-bold' : 'font-medium'}>{planet.planet}</span>
                          </div>
                        </td>
                        <td style={{
                          padding: '12px 16px',
                          border: '1px solid #d1d5db',
                          textAlign: 'center'
                        }}>
                          <span className="px-2 py-1 rounded font-semibold bg-indigo-100 text-indigo-800">
                            {planet.house}
                          </span>
                        </td>
                        <td style={{
                          padding: '12px 16px',
                          border: '1px solid #d1d5db'
                        }}>
                          <div className="flex items-center">
                            <span className="text-lg mr-2">{
                              planet.sign === 'Aries' ? '♈' :
                              planet.sign === 'Taurus' ? '♉' :
                              planet.sign === 'Gemini' ? '♊' :
                              planet.sign === 'Cancer' ? '♋' :
                              planet.sign === 'Leo' ? '♌' :
                              planet.sign === 'Virgo' ? '♍' :
                              planet.sign === 'Libra' ? '♎' :
                              planet.sign === 'Scorpio' ? '♏' :
                              planet.sign === 'Sagittarius' ? '♐' :
                              planet.sign === 'Capricorn' ? '♑' :
                              planet.sign === 'Aquarius' ? '♒' :
                              planet.sign === 'Pisces' ? '♓' : ''
                            }</span>
                            <span className="font-medium">{planet.sign}</span>
                          </div>
                        </td>
                        <td style={{
                          padding: '12px 16px',
                          border: '1px solid #d1d5db',
                          textAlign: 'center',
                          fontFamily: 'monospace'
                        }}>
                          <div className="font-semibold">
                            {formatDegrees(planet.longitude_in_rashi)}
                          </div>
                          {planet.is_retrograde && (
                            <div className="text-red-600 text-xs font-bold">R</div>
                          )}
                        </td>
                        <td style={{
                          padding: '12px 16px',
                          border: '1px solid #d1d5db'
                        }}>
                          <span className="font-medium">{planet.nakshatra.name} / {planet.nakshatra.pada}</span>
                        </td>
                        <td style={{
                          padding: '12px 16px',
                          border: '1px solid #d1d5db'
                        }}>
                          <span className={`px-2 py-1 rounded text-xs font-semibold ${
                            planet.dignity === 'Exalted' ? 'bg-green-100 text-green-800' :
                            planet.dignity === 'Debilitated' ? 'bg-red-100 text-red-800' :
                            planet.dignity === 'Own Sign' ? 'bg-blue-100 text-blue-800' :
                            planet.dignity === 'Moolatrikona' ? 'bg-yellow-100 text-yellow-800' :
                            'bg-gray-100 text-gray-800'
                          }`}>
                            {planet.dignity}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
      </div>
    );
  };

  const renderDashaContent = () => {
    if (activeSection !== 'dashas') return null;

    console.log('🕒 Rendering Dasha section');
    console.log('🕒 Chart data exists:', !!chartData);
    console.log('🕒 D1 Lagna exists:', !!chartData?.charts?.d1_lagna);

    // Check if we have the required data for DashaDisplay
    const d1Chart = chartData?.charts?.d1_lagna;
    if (!d1Chart) {
      return (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
          <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Chart Data Not Available</h3>
          <p className="text-yellow-700">Please generate a chart first to view Dasha periods.</p>
        </div>
      );
    }

    // Get Moon longitude
    const moonPlanet = d1Chart.planets.find((p: any) => p.planet === 'Moon');
    if (!moonPlanet) {
      return (
        <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
          <h3 className="text-red-800 font-semibold mb-2">❌ Moon Position Not Found</h3>
          <p className="text-red-700">Cannot calculate Dashas without Moon position.</p>
        </div>
      );
    }

    // Get planetary positions for Dasha calculation
    const planetaryPositions = d1Chart.planets.reduce((acc: any, planet: any) => {
      if (planet.planet !== 'Ascendant') {
        acc[planet.planet] = { longitude: planet.longitude };
      }
      return acc;
    }, {});

    // Construct birth datetime from metadata
    const birthDatetime = `${chartData.metadata.birth.date}T${chartData.metadata.birth.time}:00`;

    console.log('🕒 Moon longitude:', moonPlanet.longitude);
    console.log('🕒 Ascendant:', d1Chart.ascendant);
    console.log('🕒 Birth datetime:', birthDatetime);

    try {
      return (
        <DashaDisplay
          moonLongitude={moonPlanet.longitude}
          ascendantLongitude={d1Chart.ascendant}
          planetaryPositions={planetaryPositions}
          birthDatetime={birthDatetime}
        />
      );
    } catch (error) {
      console.error('❌ Error rendering DashaDisplay:', error);
      return (
        <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
          <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Dashas</h3>
          <p className="text-red-700">{String(error)}</p>
        </div>
      );
    }
  };

  const renderContent = () => {
    console.log('🔍 renderContent called, activeSection:', activeSection);
    console.log('🔍 chartData exists:', !!chartData);
    switch (activeSection) {
      case 'charts': return renderChartContent();
      case 'dashas': return renderDashaContent();
      case 'ashtakavarga':
        if (!chartData.ashtakavarga) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Ashtakavarga Data Not Available</h3>
              <p className="text-yellow-700">The backend did not return Ashtakavarga data for this chart.</p>
            </div>
          );
        }
        try {
          return <AshtakavargaDisplay ashtakavarga={chartData.ashtakavarga} />;
        } catch (error) {
          console.error('Error rendering Ashtakavarga:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Ashtakavarga</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'shadbala':
        return (
          <div className="bg-white rounded-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Shadbala (Planetary Strength)</h3>
            <div className="space-y-4">
              {chartData.shadbala?.planets?.map((planet: any, index: number) => (
                <div key={index} className="border-b pb-3">
                  <div className="flex justify-between items-center">
                    <span className="font-medium">{planet.planet}</span>
                    <span className="text-lg font-bold">{planet.total_strength}</span>
                  </div>
                  <div className="text-sm text-gray-600">{planet.strength_level}</div>
                  <div className="text-xs text-gray-500">{planet.interpretation}</div>
                </div>
              ))}
            </div>
          </div>
        );
      case 'yogas':
        return (
          <div className="bg-white rounded-lg p-6">
            <h3 className="text-lg font-semibold mb-4">Planetary Yogas ({chartData.yogas.length})</h3>
            <div className="space-y-4">
              {chartData.yogas.length === 0 ? (
                <div className="text-gray-500">No significant yogas detected</div>
              ) : (
                chartData.yogas.map((yoga: any, index: number) => (
                  <div key={index} className="border-b pb-3">
                    <div className="font-semibold">{yoga.name}</div>
                    <div className="text-sm text-gray-600">{yoga.description}</div>
                    <div className="text-sm text-blue-700">{yoga.effects}</div>
                  </div>
                ))
              )}
            </div>
          </div>
        );
      case 'transits':
        if (transitsLoading) {
          return (
            <div className="flex items-center justify-center min-h-96">
              <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
                <p className="text-gray-600">Loading transit data...</p>
              </div>
            </div>
          );
        }
        if (transitsError) {
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Loading Transits</h3>
              <p className="text-red-700">{transitsError}</p>
              <button
                onClick={fetchTransits}
                className="mt-4 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
              >
                Retry
              </button>
            </div>
          );
        }
        if (!transitsData) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Transits Data Not Available</h3>
              <p className="text-yellow-700">Loading transit data...</p>
            </div>
          );
        }
        try {
          return <TransitsDisplay transitsData={transitsData} futureTransitsData={futureTransitsData} />;
        } catch (error) {
          console.error('Error rendering Transits:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Transits</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'doshas':
        try {
          return <YogaDoshaDisplay birthData={birthData} />;
        } catch (error) {
          console.error('Error rendering Doshas:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Doshas</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'matching':
        try {
          return <KundaliMatching />;
        } catch (error) {
          console.error('Error rendering Matching:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Kundali Matching</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'events':
        if (eventsLoading) {
          return (
            <div className="flex items-center justify-center min-h-96">
              <div className="text-center">
                <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
                <p className="text-gray-600">Loading event predictions...</p>
              </div>
            </div>
          );
        }
        if (eventsError) {
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Loading Events</h3>
              <p className="text-red-700">{eventsError}</p>
              <button
                onClick={fetchEvents}
                className="mt-4 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
              >
                Retry
              </button>
            </div>
          );
        }
        if (!eventsData) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Event Predictions Not Available</h3>
              <p className="text-yellow-700">Loading event predictions...</p>
            </div>
          );
        }
        try {
          return <EventsDisplay eventsData={eventsData} />;
        } catch (error) {
          console.error('Error rendering Events:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Events</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'kp':
        const kpData = chartData?.kp_astrology;
        if (!kpData) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ KP Astrology Not Available</h3>
              <p className="text-yellow-700">KP astrology data was not included in the comprehensive chart response.</p>
              <p className="text-sm text-yellow-600 mt-2">This may be due to a backend configuration issue.</p>
            </div>
          );
        }
        try {
          return <KPAstrologyDisplay kpData={kpData} />;
        } catch (error) {
          console.error('Error rendering KP Astrology:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering KP Astrology</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'nadi':
        const nadiData = chartData?.nadi_astrology;
        if (!nadiData) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Nadi Astrology Not Available</h3>
              <p className="text-yellow-700">Nadi astrology data was not included in the comprehensive chart response.</p>
              <p className="text-sm text-yellow-600 mt-2">This may be due to a backend configuration issue.</p>
            </div>
          );
        }
        try {
          return <NadiAstrologyDisplay nadiData={nadiData} />;
        } catch (error) {
          console.error('Error rendering Nadi Astrology:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Nadi Astrology</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'bhava':
        const bhavaData = (chartData as any)?.bhava_chart;
        if (!bhavaData) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Bhava Chart Not Available</h3>
              <p className="text-yellow-700">Bhava chart data was not included in the comprehensive response.</p>
              <p className="text-sm text-yellow-600 mt-2">This feature was recently added and may require a backend restart.</p>
            </div>
          );
        }
        try {
          // Build planetary position table similar to divisional charts
          const planetsInBhava: any[] = [];
          
          bhavaData.houses?.forEach((house: any) => {
            house.planets?.forEach((planet: any) => {
              planetsInBhava.push({
                planet: planet.planet,
                house: house.house_number,
                sign: house.sign,
                degree: planet.degree,
                bhava_madhya: house.bhava_madhya,
                distance_from_madhya: planet.distance_from_madhya,
                strength: planet.bhava_strength,
                strength_level: planet.strength_level,
                retrograde: planet.retrograde
              });
            });
          });
          
          return (
            <div className="w-full space-y-8 flex flex-col items-center">
              {/* Chart Header */}
              <div className="w-full max-w-4xl bg-gradient-to-r from-green-600 to-teal-600 rounded-lg shadow-lg p-6 text-center text-white">
                <h3 className="text-2xl font-bold mb-2">Bhava Chart (House-Based Analysis)</h3>
                <p className="text-green-100 mb-3 text-sm">
                  Equal house divisions from ascendant showing planetary strength based on proximity to Bhava Madhya (house center)
                </p>
                <div className="flex justify-center gap-4">
                  <div className="inline-block bg-white bg-opacity-20 px-4 py-2 rounded-lg">
                    <span className="font-semibold">House System:</span> {bhavaData.house_system.replace('_', ' ').toUpperCase()}
                  </div>
                  <div className="inline-block bg-white bg-opacity-20 px-4 py-2 rounded-lg">
                    <span className="font-semibold">Ascendant:</span> {bhavaData.ascendant_degree.toFixed(2)}°
                  </div>
                </div>
              </div>

              {/* Planetary Positions Table - Match D1 Chart Style */}
              <div className="w-full max-w-4xl bg-white rounded-lg shadow-xl overflow-hidden">
                <div className="bg-green-600 p-4">
                  <h4 className="font-bold text-white text-center text-lg">Planetary Positions in Bhava Chart</h4>
                </div>
                <div className="overflow-x-auto p-6">
                  <table style={{
                    width: '100%',
                    borderCollapse: 'collapse',
                    border: '2px solid #059669'
                  }}>
                    <thead>
                      <tr style={{ backgroundColor: '#10b981' }}>
                        <th style={{
                          padding: '12px 16px',
                          textAlign: 'left',
                          fontWeight: '600',
                          color: 'white',
                          border: '1px solid #059669',
                          fontSize: '14px'
                        }}>Planet</th>
                        <th style={{
                          padding: '12px 16px',
                          textAlign: 'center',
                          fontWeight: '600',
                          color: 'white',
                          border: '1px solid #059669',
                          fontSize: '14px'
                        }}>House</th>
                        <th style={{
                          padding: '12px 16px',
                          textAlign: 'left',
                          fontWeight: '600',
                          color: 'white',
                          border: '1px solid #059669',
                          fontSize: '14px'
                        }}>Sign (Rāśi)</th>
                        <th style={{
                          padding: '12px 16px',
                          textAlign: 'center',
                          fontWeight: '600',
                          color: 'white',
                          border: '1px solid #059669',
                          fontSize: '14px'
                        }}>Degree</th>
                        <th style={{
                          padding: '12px 16px',
                          textAlign: 'center',
                          fontWeight: '600',
                          color: 'white',
                          border: '1px solid #059669',
                          fontSize: '14px'
                        }}>Bhava Madhya</th>
                        <th style={{
                          padding: '12px 16px',
                          textAlign: 'center',
                          fontWeight: '600',
                          color: 'white',
                          border: '1px solid #059669',
                          fontSize: '14px'
                        }}>Distance</th>
                        <th style={{
                          padding: '12px 16px',
                          textAlign: 'center',
                          fontWeight: '600',
                          color: 'white',
                          border: '1px solid #059669',
                          fontSize: '14px'
                        }}>Strength</th>
                      </tr>
                    </thead>
                    <tbody>
                      {planetsInBhava.map((planet: any, index: number) => (
                        <tr key={index} className="hover:bg-gray-50 transition-colors">
                          <td style={{
                            padding: '12px 16px',
                            border: '1px solid #d1d5db'
                          }}>
                            <span className="font-medium">
                              {planet.planet}
                              {planet.retrograde && <span className="text-red-600 ml-1 text-xs font-bold">R</span>}
                            </span>
                          </td>
                          <td style={{
                            padding: '12px 16px',
                            border: '1px solid #d1d5db',
                            textAlign: 'center'
                          }}>
                            <span className="px-2 py-1 rounded font-semibold bg-green-100 text-green-800">
                              {planet.house}
                            </span>
                          </td>
                          <td style={{
                            padding: '12px 16px',
                            border: '1px solid #d1d5db'
                          }}>
                            <span className="font-medium">{planet.sign}</span>
                          </td>
                          <td style={{
                            padding: '12px 16px',
                            border: '1px solid #d1d5db',
                            textAlign: 'center',
                            fontFamily: 'monospace'
                          }}>
                            <span className="font-semibold">{planet.degree.toFixed(2)}°</span>
                          </td>
                          <td style={{
                            padding: '12px 16px',
                            border: '1px solid #d1d5db',
                            textAlign: 'center',
                            fontFamily: 'monospace'
                          }}>
                            <span className="font-semibold text-gray-600">{planet.bhava_madhya.toFixed(2)}°</span>
                          </td>
                          <td style={{
                            padding: '12px 16px',
                            border: '1px solid #d1d5db',
                            textAlign: 'center',
                            fontFamily: 'monospace'
                          }}>
                            <span className="font-semibold text-gray-600">{planet.distance_from_madhya.toFixed(2)}°</span>
                          </td>
                          <td style={{
                            padding: '12px 16px',
                            border: '1px solid #d1d5db',
                            textAlign: 'center'
                          }}>
                            <div className="flex flex-col items-center gap-1">
                              <span className="font-mono font-semibold">{planet.strength?.toFixed(1)}</span>
                              <span className={`text-xs px-2 py-1 rounded font-semibold ${
                                planet.strength_level === 'Strong' || planet.strength_level === 'Very Strong' ? 'bg-green-100 text-green-800' :
                                planet.strength_level === 'Moderate' ? 'bg-yellow-100 text-yellow-800' :
                                'bg-red-100 text-red-800'
                              }`}>
                                {planet.strength_level}
                              </span>
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* House Summary */}
              <div className="w-full max-w-4xl bg-gradient-to-br from-green-50 to-teal-50 rounded-lg p-6 border border-green-200">
                <h4 className="font-semibold text-lg mb-4 text-green-900">📊 Bhava Analysis Summary</h4>
                <div className="grid grid-cols-2 gap-4">
                  <div className="bg-white rounded-lg p-4 shadow-sm">
                    <div className="text-sm text-gray-600 mb-1">Strongest Houses</div>
                    <div className="font-semibold text-green-700">
                      {bhavaData.strongest_houses?.map((h: number) => `H${h}`).join(', ') || 'N/A'}
                    </div>
                  </div>
                  <div className="bg-white rounded-lg p-4 shadow-sm">
                    <div className="text-sm text-gray-600 mb-1">Empty Houses</div>
                    <div className="font-semibold text-gray-700">
                      {bhavaData.empty_houses?.map((h: number) => `H${h}`).join(', ') || 'None'}
                    </div>
                  </div>
                </div>
                <div className="mt-4 text-sm text-gray-700 bg-white rounded-lg p-4">
                  <strong>Note:</strong> Planets closer to Bhava Madhya (house center) are considered stronger. 
                  This chart shows timing of events and house-based dasha predictions.
                </div>
              </div>
            </div>
          );
        } catch (error) {
          console.error('Error rendering Bhava Chart:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Bhava Chart</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'mrityu':
        const mrityuData = (chartData as any)?.mrityu_bhaga;
        if (!mrityuData) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Mrityu Bhaga Not Available</h3>
              <p className="text-yellow-700">Mrityu Bhaga data was not included in the comprehensive response.</p>
              <p className="text-sm text-yellow-600 mt-2">This feature was recently added and may require a backend restart.</p>
            </div>
          );
        }
        try {
          return (
            <div className="w-full space-y-8 flex flex-col items-center">
              {/* Chart Header */}
              <div className="w-full max-w-4xl bg-gradient-to-r from-red-600 to-orange-600 rounded-lg shadow-lg p-6 text-center text-white">
                <h3 className="text-2xl font-bold mb-2">Mrityu Bhaga Analysis (Critical Degrees)</h3>
                <p className="text-red-100 mb-3 text-sm">
                  Analysis of planets on sensitive degrees that indicate challenges or vulnerable areas
                </p>
                <div className="inline-block bg-white bg-opacity-20 px-4 py-2 rounded-lg">
                  <span className="font-semibold">Orb Used:</span> ±1.0°
                </div>
              </div>

              {/* Affected Planets Table */}
              {mrityuData.affected_planets && mrityuData.affected_planets.length > 0 ? (
                <div className="w-full max-w-4xl bg-white rounded-lg shadow-xl overflow-hidden">
                  <div className="bg-red-600 p-4">
                    <h4 className="font-bold text-white text-center text-lg">⚠️ Planets on Critical Degrees</h4>
                  </div>
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead className="bg-red-50">
                        <tr>
                          <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Planet</th>
                          <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Sign</th>
                          <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Position</th>
                          <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Critical Degree</th>
                          <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Distance</th>
                          <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Severity</th>
                        </tr>
                      </thead>
                      <tbody>
                        {mrityuData.affected_planets.map((planet: any, index: number) => (
                          <tr key={index} className="hover:bg-red-50 transition-colors">
                            <td className="px-4 py-3 border-b">
                              <span className="font-medium text-gray-900">{planet.planet || 'N/A'}</span>
                            </td>
                            <td className="px-4 py-3 border-b text-gray-700">{planet.sign || 'N/A'}</td>
                            <td className="px-4 py-3 border-b text-gray-700 font-mono text-sm">
                              {planet.longitude != null ? `${planet.longitude.toFixed(2)}°` : 'N/A'}
                            </td>
                            <td className="px-4 py-3 border-b text-gray-700 font-mono text-sm">
                              {planet.mrityu_bhaga_degree != null ? `${planet.mrityu_bhaga_degree}°` : 'N/A'}
                            </td>
                            <td className="px-4 py-3 border-b text-gray-600 font-mono text-sm">
                              {planet.distance != null ? `${Math.abs(planet.distance).toFixed(2)}°` : 'N/A'}
                            </td>
                            <td className="px-4 py-3 border-b">
                              <span className={`px-2 py-1 rounded text-xs font-semibold ${
                                planet.severity === 'critical' ? 'bg-red-100 text-red-800' :
                                planet.severity === 'high' ? 'bg-orange-100 text-orange-800' :
                                planet.severity === 'moderate' ? 'bg-yellow-100 text-yellow-800' :
                                'bg-gray-100 text-gray-800'
                              }`}>
                                {planet.severity?.toUpperCase() || 'N/A'}
                              </span>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                  
                  {/* Remedies Section */}
                  <div className="bg-orange-50 p-4 border-t">
                    <h5 className="font-semibold text-orange-900 mb-2">🔥 Remedial Measures</h5>
                    {mrityuData.affected_planets[0]?.remedies && (
                      <ul className="list-disc list-inside space-y-1 text-sm text-gray-700">
                        {mrityuData.affected_planets[0].remedies.map((remedy: string, idx: number) => (
                          <li key={idx}>{remedy}</li>
                        ))}
                      </ul>
                    )}
                  </div>
                </div>
              ) : (
                <div className="w-full max-w-4xl bg-gradient-to-br from-green-50 to-teal-50 rounded-lg p-8 text-center border border-green-200">
                  <div className="text-6xl mb-4">✅</div>
                  <h4 className="text-xl font-semibold text-green-800 mb-2">Favorable Configuration</h4>
                  <p className="text-green-700">No planets are positioned on Mrityu Bhaga (critical degrees)</p>
                </div>
              )}

              {/* All Planets Summary Table */}
              <div className="w-full max-w-4xl bg-white rounded-lg shadow-xl overflow-hidden">
                <div className="bg-gray-600 p-4">
                  <h4 className="font-bold text-white text-center text-lg">Complete Planetary Analysis</h4>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Planet</th>
                        <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Sign</th>
                        <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Degree in Sign</th>
                        <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Status</th>
                        <th className="px-4 py-3 text-left text-sm font-semibold text-gray-700 border-b">Distance</th>
                      </tr>
                    </thead>
                    <tbody>
                      {mrityuData.all_planets && Object.values(mrityuData.all_planets).map((planet: any, index: number) => (
                        <tr key={index} className="hover:bg-gray-50 transition-colors">
                          <td className="px-4 py-3 border-b">
                            <span className="font-medium text-gray-900">{planet.planet || 'N/A'}</span>
                          </td>
                          <td className="px-4 py-3 border-b text-gray-700">{planet.sign || 'N/A'}</td>
                          <td className="px-4 py-3 border-b text-gray-700 font-mono text-sm">
                            {planet.planet_degree_in_sign != null ? `${planet.planet_degree_in_sign.toFixed(2)}°` : 'N/A'}
                          </td>
                          <td className="px-4 py-3 border-b">
                            <span className={`px-2 py-1 rounded text-xs font-semibold ${
                              planet.is_on_mrityu_bhaga ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800'
                            }`}>
                              {planet.is_on_mrityu_bhaga ? '⚠️ CRITICAL' : '✓ SAFE'}
                            </span>
                          </td>
                          <td className="px-4 py-3 border-b text-gray-600 text-sm">
                            {planet.distance != null ? `${planet.distance.toFixed(2)}°` : 'N/A'}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* Information Box */}
              <div className="w-full max-w-4xl bg-gradient-to-br from-blue-50 to-indigo-50 rounded-lg p-6 border border-blue-200">
                <h4 className="font-semibold text-lg mb-2 text-blue-900">📖 About Mrityu Bhaga</h4>
                <p className="text-sm text-gray-700 mb-2">
                  Mrityu Bhaga refers to specific degrees in each sign that are considered sensitive or challenging in Vedic astrology. 
                  These are NOT literal predictions of death, but rather indicate areas requiring extra care and attention.
                </p>
                <p className="text-sm text-gray-700">
                  <strong>Traditional Degrees:</strong> Each sign has a specific critical degree - Aries: 26°, Taurus: 12°, Gemini: 13°, etc.
                </p>
              </div>
            </div>
          );
        } catch (error) {
          console.error('Error rendering Mrityu Bhaga:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Mrityu Bhaga</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'aragala':
        const aragalaData = (chartData as any)?.aragala;
        if (!aragalaData) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Aragala Not Available</h3>
              <p className="text-yellow-700">Aragala (Jaimini interventions/obstructions) data was not included in the response.</p>
              <p className="text-sm text-yellow-600 mt-2">This feature is included by default in comprehensive charts.</p>
            </div>
          );
        }
        try {
          return <AragalaDisplay aragalaData={aragalaData} />;
        } catch (error) {
          console.error('Error rendering Aragala:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Aragala</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'dagdha':
        try {
          return (
            <DagdhaLagnaToolDisplay
              initialLatitude={chartData.metadata?.birth?.coordinates?.lat}
              initialLongitude={chartData.metadata?.birth?.coordinates?.lon}
              initialLocation={chartData.metadata?.birth?.location_text}
            />
          );
        } catch (error) {
          console.error('Error rendering Dagdha Lagna Tool:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Dagdha Lagna Tool</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'varshaphal':
        const varshaphalData = (chartData as any)?.varshaphal;
        if (!varshaphalData) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Varshaphal Not Available</h3>
              <p className="text-yellow-700">Varshaphal (Annual Chart) data was not included in the response.</p>
              <p className="text-sm text-yellow-600 mt-2">This feature may need to be requested separately.</p>
            </div>
          );
        }
        try {
          return <VarshaphalDisplay varshaphalData={varshaphalData} />;
        } catch (error) {
          console.error('Error rendering Varshaphal:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Varshaphal</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      case 'brigu':
        const briguData = (chartData as any)?.brigu_utilities;
        if (!briguData) {
          return (
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-8 text-center">
              <h3 className="text-yellow-800 font-semibold mb-2">⚠️ Brigu Utilities Not Available</h3>
              <p className="text-yellow-700">Brigu utilities data was not included in the response.</p>
              <p className="text-sm text-yellow-600 mt-2">This feature may need to be enabled in backend.</p>
            </div>
          );
        }
        try {
          return <BriguUtilitiesDisplay briguData={briguData} />;
        } catch (error) {
          console.error('Error rendering Brigu Utilities:', error);
          return (
            <div className="bg-red-50 border border-red-200 rounded-lg p-8 text-center">
              <h3 className="text-red-800 font-semibold mb-2">❌ Error Rendering Brigu Utilities</h3>
              <p className="text-red-700">{String(error)}</p>
            </div>
          );
        }
      default:
        return null;
    }
  };

  return (
    <div className="w-full p-6">
      {/* Header with Download */}
      <div className="max-w-7xl mx-auto bg-white rounded-lg shadow-lg p-6 mb-6">
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Comprehensive Vedic Chart
            </h1>
            <h2 className="text-xl text-gray-700">{chartData.metadata.name}</h2>
            <p className="text-gray-500">
              Born: {chartData.metadata.birth.date} at {chartData.metadata.birth.time} ({chartData.metadata.birth.timezone})
            </p>
            <p className="text-gray-500">Location: {chartData.metadata.birth.location_text}</p>
          </div>
          
          <button
            onClick={downloadJSON}
            disabled={downloadingJSON}
            className="flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 transition-colors"
          >
            {downloadingJSON ? (
              <>
                <div className="animate-spin h-4 w-4 border-2 border-white border-t-transparent rounded-full" />
                Generating...
              </>
            ) : (
              <>
                <Download className="w-4 h-4" />
                Download Complete JSON
              </>
            )}
          </button>
        </div>
      </div>

      <div className="max-w-7xl mx-auto flex flex-col lg:flex-row gap-6">
        {/* Left Sidebar Menu */}
        <div className="lg:w-80 w-full flex-shrink-0 bg-white rounded-lg shadow-lg p-4">
          <h3 className="text-lg font-semibold mb-4 text-gray-800">Analysis Menu</h3>
          
          <nav className="space-y-2">
            {/* Charts Section */}
            <div>
              <button
                onClick={() => setActiveSection('charts')}
                className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                  activeSection === 'charts' ? 'bg-blue-100 text-blue-800' : 'hover:bg-gray-50'
                }`}
              >
                {getMenuIcon('charts')}
                <span className="font-medium">Charts</span>
              </button>
              
              {activeSection === 'charts' && (
                <div className="ml-8 mt-2 space-y-1">
                  {(['d1', 'd9', 'd10', 'karakamsha', 'd3', 'd7', 'd12', 'd16', 'd20', 'd24', 'd27', 'd30', 'd60'] as ChartType[]).map((chart) => (
                    <button
                      key={chart}
                      onClick={() => setActiveChart(chart)}
                      className={`w-full text-left px-3 py-2 text-sm rounded transition-colors ${
                        activeChart === chart ? 'bg-blue-50 text-blue-700' : 'hover:bg-gray-50'
                      }`}
                    >
                      {getChartName(chart)}
                    </button>
                  ))}
                </div>
              )}
            </div>

            {/* Other Sections */}
            {(['dashas', 'shadbala', 'ashtakavarga', 'yogas', 'doshas', 'matching', 'transits', 'events'] as MenuSection[]).map((section) => (
              <button
                key={section}
                onClick={() => setActiveSection(section)}
                className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                  activeSection === section ? 'bg-blue-100 text-blue-800' : 'hover:bg-gray-50'
                }`}
              >
                {getMenuIcon(section)}
                <span className="font-medium capitalize">{section === 'doshas' ? 'Doshas & Yogas' : section === 'matching' ? 'Kundali Matching' : section}</span>
              </button>
            ))}
            
            {/* KP Astrology Section */}
            <button
              onClick={() => setActiveSection('kp')}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                activeSection === 'kp' ? 'bg-purple-100 text-purple-800' : 'hover:bg-gray-50'
              }`}
            >
              {getMenuIcon('kp')}
              <span className="font-medium">KP Astrology</span>
            </button>
            
            {/* Nadi Astrology Section */}
            <button
              onClick={() => setActiveSection('nadi')}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                activeSection === 'nadi' ? 'bg-pink-100 text-pink-800' : 'hover:bg-gray-50'
              }`}
            >
              {getMenuIcon('nadi')}
              <span className="font-medium">Nadi Astrology</span>
            </button>
            
            {/* Bhava Chart Section */}
            <button
              onClick={() => setActiveSection('bhava')}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                activeSection === 'bhava' ? 'bg-green-100 text-green-800' : 'hover:bg-gray-50'
              }`}
            >
              {getMenuIcon('bhava')}
              <span className="font-medium">Bhava Chart</span>
            </button>
            
            {/* Mrityu Bhaga Section */}
            <button
              onClick={() => setActiveSection('mrityu')}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                activeSection === 'mrityu' ? 'bg-red-100 text-red-800' : 'hover:bg-gray-50'
              }`}
            >
              {getMenuIcon('mrityu')}
              <span className="font-medium">Mrityu Bhaga</span>
            </button>
            
            {/* Aragala Section */}
            <button
              onClick={() => setActiveSection('aragala')}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                activeSection === 'aragala' ? 'bg-teal-100 text-teal-800' : 'hover:bg-gray-50'
              }`}
            >
              {getMenuIcon('aragala')}
              <span className="font-medium">Aragala</span>
            </button>

            {/* Dagdha Lagna Tool */}
            <button
              onClick={() => setActiveSection('dagdha')}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                activeSection === 'dagdha' ? 'bg-orange-100 text-orange-800' : 'hover:bg-gray-50'
              }`}
            >
              {getMenuIcon('dagdha')}
              <span className="font-medium">Dagdha Lagna Tool</span>
            </button>
            
            {/* Varshaphal Section */}
            <button
              onClick={() => setActiveSection('varshaphal')}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                activeSection === 'varshaphal' ? 'bg-yellow-100 text-yellow-800' : 'hover:bg-gray-50'
              }`}
            >
              {getMenuIcon('varshaphal')}
              <span className="font-medium">Varshaphal</span>
            </button>
            
            {/* Brigu Utilities Section */}
            <button
              onClick={() => setActiveSection('brigu')}
              className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-colors ${
                activeSection === 'brigu' ? 'bg-indigo-100 text-indigo-800' : 'hover:bg-gray-50'
              }`}
            >
              {getMenuIcon('brigu')}
              <span className="font-medium">Brigu Utilities</span>
            </button>
          </nav>
        </div>

        {/* Main Content Area */}
        <div className="flex-1 min-h-96">
          {renderContent()}
        </div>
      </div>

    </div>
  );
};

export default ComprehensiveChartMenu;