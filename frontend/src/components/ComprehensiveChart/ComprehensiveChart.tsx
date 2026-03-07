import React, { useState, useEffect } from 'react';
import { Download, FileJson, ChevronDown, ChevronRight, Star, Calendar, TrendingUp, Zap, HelpCircle } from 'lucide-react';
import { comprehensiveAPI } from '../../services/api';
import { ShadbalaDisplay } from './ShadbalaDisplay';
import KarakamshaDisplay from '../KarakamshaDisplay';
import DashaDisplay from '../DashaDisplay';
import BriguUtilitiesDisplay from '../BriguUtilitiesDisplay';
import VarshaphalDisplay from '../VarshaphalDisplay';
import BhavaChartDisplay from '../BhavaChartDisplay';
import MrityuBhagaDisplay from '../MrityuBhagaDisplay';
import { getPlanetName, getSignName } from '../../utils/planetHelpers';

interface BirthData {
  name: string;
  birth_datetime: string;
  latitude: number;
  longitude: number;
  location_name: string;
  timezone: string;
  ayanamsa_type?: string;
}

interface ComprehensiveChartProps {
  birthData: BirthData;
}

interface PlanetInChart {
  // Old API fields (backward compat)
  planet: string;
  sign: string;
  
  // New API fields (v1.0)
  name?: string;
  sign_name?: string;
  sign_index?: number;
  
  // Common fields
  longitude: number;
  longitude_in_rashi: number;
  house: number;
  nakshatra: string | { name: string; number?: number; pada?: number };
  pada: number;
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

interface Yoga {
  name: string;
  type: string;
  planets_involved: string[];
  houses_involved: number[];
  strength: string;
  description: string;
  effects: string;
}

interface ShadbalaBreakdown {
  sthana_bala: number;
  dig_bala: number;
  kala_bala: number;
  chesta_bala: number;
  naisargika_bala: number;
  drik_bala: number;
}

interface PlanetStrength {
  planet: string;
  total_strength: number;
  required_strength: number;
  strength_ratio: number;
  breakdown: ShadbalaBreakdown;
  strength_level: string;
  interpretation: string;
}

interface HouseScore {
  house: number;
  score: number;
  interpretation: string;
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
    d1_rashi: Chart;
    d3_drekkana?: Chart;
    d9_navamsa: Chart;
    d10_dasamsa: Chart;
    karakamsha?: any;  // Karakamsha chart data
    other_vargas: { [key: string]: Chart };
  };
  panchanga: {
    tithi: string;
    nakshatra: string;
    yoga: string;
    karana: string;
    vara: string;
    sunrise: string;
    sunset: string;
    rahukala: string;
    gulikakala: string;
  };
  shadbala: {
    planets: PlanetStrength[];
    required_strengths: { [planet: string]: number };
  };
  ashtakavarga: {
    summary: {
      sarvashtakavarga: HouseScore[];
    };
  };
  dasha: {
    vimshottari: {
      current: {
        mahadasha: string;
        antardasha: string;
        pratyantardasha?: string;
      };
      timeline: any[];
    };
    yogini?: {  // Now included by default from backend
      current: any;
      timeline: any[];
    };
    chara?: {  // Now included by default from backend
      current: any;
      timeline: any[];
    };
  };
  yogas: Yoga[];
  transits: any[];
  event_triggers: any[];
  ai_guidance: string[];
}

export const ComprehensiveChart: React.FC<ComprehensiveChartProps> = ({ birthData }) => {
  const [chartData, setChartData] = useState<ComprehensiveChartData | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [downloadingJSON, setDownloadingJSON] = useState(false);
  const [expandedSections, setExpandedSections] = useState<Set<string>>(new Set(['basic-info', 'panchanga']));
  const [showHelp, setShowHelp] = useState(false);
  const [loadingVarshaphal, setLoadingVarshaphal] = useState(false);
  const [varshaphalYear, setVarshaphalYear] = useState(new Date().getFullYear());

  useEffect(() => {
    generateChart();
  }, [birthData]);

  const generateChart = async () => {
    setLoading(true);
    setError(null);
    
    try {
      // Note: Backend now returns all 3 dasha systems (Vimshottari, Yogini, Chara) by default
      const data = await comprehensiveAPI.generate(birthData);
      console.log('📊 Comprehensive Chart Response:', data);
      console.log('🎯 Karakamsha Data:', data.charts?.karakamsha);
      console.log('🔮 Dasha Systems:', Object.keys(data.dasha || {}));
      console.log('📊 D1 Rashi Chart:', data.charts?.d1_rashi);
      console.log('🔮 Brigu Utilities:', data.brigu_utilities);
      console.log('📅 Varshaphal:', data.varshaphal);
      setChartData(data);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate comprehensive chart');
      console.error('❌ Chart Generation Error:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadVarshaphal = async () => {
    if (!chartData) return;

    setLoadingVarshaphal(true);
    try {
      // Regenerate chart with Varshaphal enabled
      const data = await comprehensiveAPI.generate({
        ...birthData,
        include_varshaphal: true,
        varshaphal_year: varshaphalYear
      });
      
      console.log('📅 Varshaphal loaded:', data.varshaphal);
      setChartData(data);
      
      // Auto-expand Varshaphal section
      const newExpanded = new Set(expandedSections);
      newExpanded.add('varshaphal');
      setExpandedSections(newExpanded);
      
      // Scroll to Varshaphal section
      setTimeout(() => {
        const varshaphalSection = document.getElementById('varshaphal-section');
        if (varshaphalSection) {
          varshaphalSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }, 300);
    } catch (err) {
      console.error('Varshaphal loading failed:', err);
      alert('Failed to load Varshaphal. Please try again.');
    } finally {
      setLoadingVarshaphal(false);
    }
  };

  const downloadJSON = async () => {
    if (!chartData) return;

    setDownloadingJSON(true);
    try {
      // Note: Downloaded file includes all 3 dasha systems by default
      const blob = await comprehensiveAPI.downloadJSON(birthData);

      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `vedic_comprehensive_chart_${chartData.metadata.name.replace(/\s+/g, '_').toLowerCase()}_${new Date().toISOString().split('T')[0]}.json`;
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

  const toggleSection = (section: string) => {
    const newExpanded = new Set(expandedSections);
    if (newExpanded.has(section)) {
      newExpanded.delete(section);
    } else {
      newExpanded.add(section);
    }
    setExpandedSections(newExpanded);
  };

  const getSectionIcon = (section: string) => {
    const icons: { [key: string]: React.ReactElement } = {
      'basic-info': <Calendar className="w-5 h-5" />,
      'charts': <Star className="w-5 h-5" />,
      'strengths': <TrendingUp className="w-5 h-5" />,
      'yogas': <Zap className="w-5 h-5" />,
      'dashas': <Calendar className="w-5 h-5" />,
      'panchanga': <Calendar className="w-5 h-5" />
    };
    return icons[section] || <Star className="w-5 h-5" />;
  };

  const getYogaStrengthColor = (strength: string) => {
    switch (strength.toLowerCase()) {
      case 'very strong': return 'bg-green-500';
      case 'strong': return 'bg-blue-500';
      case 'moderate': return 'bg-yellow-500';
      case 'weak': return 'bg-red-500';
      default: return 'bg-gray-500';
    }
  };

  // Enhanced tooltip component
  const Tooltip = ({ text, children }: { text: string; children: React.ReactNode }) => (
    <div style={{ position: 'relative', display: 'inline-block' }}>
      {children}
      {showHelp && (
        <div style={{
          position: 'absolute',
          bottom: '100%',
          left: '50%',
          transform: 'translateX(-50%)',
          backgroundColor: '#1f2937',
          color: 'white',
          padding: '0.75rem',
          borderRadius: '0.5rem',
          fontSize: '0.75rem',
          whiteSpace: 'pre-line',
          maxWidth: '200px',
          zIndex: 10,
          marginBottom: '0.5rem',
          textAlign: 'left'
        }}>
          {text}
        </div>
      )}
    </div>
  );

  if (loading) {
    return (
      <div style={{
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        minHeight: '400px',
        backgroundColor: '#f9fafb',
        borderRadius: '1rem',
        margin: '2rem 0'
      }}>
        <div style={{ textAlign: 'center' }}>
          <div style={{
            width: '4rem',
            height: '4rem',
            border: '4px solid #e5e7eb',
            borderTop: '4px solid #3b82f6',
            borderRadius: '50%',
            animation: 'spin 1s linear infinite',
            margin: '0 auto 1rem'
          }}></div>
          <h3 style={{ color: '#374151', fontSize: '1.25rem', fontWeight: '600', marginBottom: '0.5rem' }}>
            ✨ Generating Your Comprehensive Chart
          </h3>
          <p style={{ color: '#6b7280', fontSize: '0.875rem' }}>
            Calculating planetary positions, strengths, yogas, and insights...
          </p>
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

  return (
    <div style={{
      maxWidth: '1200px',
      margin: '0 auto',
      padding: '2rem 1rem',
      background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
      minHeight: '100vh'
    }}>
      {/* Enhanced Header */}
      <div style={{
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        borderRadius: '1.5rem',
        padding: '3rem 2rem',
        color: 'white',
        boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
        marginBottom: '2rem'
      }}>
        <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🌟</div>
          <h1 style={{
            fontSize: '3rem',
            fontWeight: 'bold',
            marginBottom: '1rem',
            margin: 0
          }}>
            Comprehensive Vedic Analysis
          </h1>
          <h2 style={{
            fontSize: '1.75rem',
            fontWeight: '600',
            marginBottom: '1rem',
            opacity: 0.95
          }}>{chartData.metadata.name}</h2>
          <div style={{
            fontSize: '1rem',
            opacity: 0.9,
            marginBottom: '2rem'
          }}>
            <div>Born: {chartData.metadata.birth.date} at {chartData.metadata.birth.time}</div>
            <div>Location: {chartData.metadata.birth.location_text}</div>
          </div>
          
          {/* Enhanced Control Bar */}
          <div style={{
            display: 'flex',
            gap: '1rem',
            justifyContent: 'center',
            flexWrap: 'wrap',
            alignItems: 'center'
          }}>
            <button
              onClick={() => setShowHelp(!showHelp)}
              style={{
                padding: '0.75rem 1.5rem',
                backgroundColor: showHelp ? 'rgba(255, 255, 255, 0.2)' : 'rgba(255, 255, 255, 0.1)',
                color: 'white',
                border: '2px solid rgba(255, 255, 255, 0.3)',
                borderRadius: '0.75rem',
                fontSize: '0.875rem',
                fontWeight: '600',
                cursor: 'pointer',
                transition: 'all 0.2s',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = 'rgba(255, 255, 255, 0.2)';
                e.currentTarget.style.transform = 'translateY(-2px)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = showHelp ? 'rgba(255, 255, 255, 0.2)' : 'rgba(255, 255, 255, 0.1)';
                e.currentTarget.style.transform = 'translateY(0)';
              }}
            >
              <HelpCircle size={16} />
              {showHelp ? 'Hide Explanations' : 'Show Explanations'}
            </button>
            
            {/* Load Varshaphal Button */}
            {!chartData?.varshaphal && (
              <button
                onClick={loadVarshaphal}
                disabled={loadingVarshaphal}
                style={{
                  padding: '0.75rem 1.5rem',
                  backgroundColor: loadingVarshaphal ? 'rgba(251, 191, 36, 0.3)' : 'rgba(251, 191, 36, 0.2)',
                  color: 'white',
                  border: '2px solid rgba(251, 191, 36, 0.5)',
                  borderRadius: '0.75rem',
                  fontSize: '0.875rem',
                  fontWeight: '600',
                  cursor: loadingVarshaphal ? 'not-allowed' : 'pointer',
                  transition: 'all 0.2s',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '0.5rem',
                  opacity: loadingVarshaphal ? 0.6 : 1
                }}
                onMouseEnter={(e) => {
                  if (!loadingVarshaphal) {
                    e.currentTarget.style.backgroundColor = 'rgba(251, 191, 36, 0.35)';
                    e.currentTarget.style.transform = 'translateY(-2px)';
                  }
                }}
                onMouseLeave={(e) => {
                  if (!loadingVarshaphal) {
                    e.currentTarget.style.backgroundColor = 'rgba(251, 191, 36, 0.2)';
                    e.currentTarget.style.transform = 'translateY(0)';
                  }
                }}
              >
                {loadingVarshaphal ? (
                  <>
                    <div style={{
                      width: '1rem',
                      height: '1rem',
                      border: '2px solid rgba(255, 255, 255, 0.3)',
                      borderTop: '2px solid white',
                      borderRadius: '50%',
                      animation: 'spin 1s linear infinite'
                    }} />
                    Loading...
                  </>
                ) : (
                  <>
                    <Calendar size={16} />
                    Annual Chart ({varshaphalYear})
                  </>
                )}
              </button>
            )}

            <button
              onClick={downloadJSON}
              disabled={downloadingJSON}
              style={{
                padding: '0.75rem 1.5rem',
                backgroundColor: 'rgba(255, 255, 255, 0.15)',
                color: 'white',
                border: '2px solid rgba(255, 255, 255, 0.3)',
                borderRadius: '0.75rem',
                fontSize: '0.875rem',
                fontWeight: '600',
                cursor: downloadingJSON ? 'not-allowed' : 'pointer',
                transition: 'all 0.2s',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem',
                opacity: downloadingJSON ? 0.6 : 1
              }}
              onMouseEnter={(e) => {
                if (!downloadingJSON) {
                  e.currentTarget.style.backgroundColor = 'rgba(255, 255, 255, 0.25)';
                  e.currentTarget.style.transform = 'translateY(-2px)';
                }
              }}
              onMouseLeave={(e) => {
                if (!downloadingJSON) {
                  e.currentTarget.style.backgroundColor = 'rgba(255, 255, 255, 0.15)';
                  e.currentTarget.style.transform = 'translateY(0)';
                }
              }}
            >
              {downloadingJSON ? (
                <>
                  <div style={{
                    width: '1rem',
                    height: '1rem',
                    border: '2px solid rgba(255, 255, 255, 0.3)',
                    borderTop: '2px solid white',
                    borderRadius: '50%',
                    animation: 'spin 1s linear infinite'
                  }} />
                  Generating...
                </>
              ) : (
                <>
                  <Download size={16} />
                  Download JSON
                </>
              )}
            </button>
          </div>
        </div>

        {/* Quick Stats Bar */}
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1rem',
          marginTop: '1.5rem',
          fontSize: '0.875rem'
        }}>
          <div style={{
            backgroundColor: 'rgba(255, 255, 255, 0.1)',
            padding: '0.75rem',
            borderRadius: '0.5rem',
            textAlign: 'center'
          }}>
            <div style={{ opacity: 0.8, marginBottom: '0.25rem' }}>Ayanamsha</div>
            <div style={{ fontWeight: '600' }}>{chartData.metadata.ayanamsha}</div>
          </div>
          <div style={{
            backgroundColor: 'rgba(255, 255, 255, 0.1)',
            padding: '0.75rem',
            borderRadius: '0.5rem',
            textAlign: 'center'
          }}>
            <div style={{ opacity: 0.8, marginBottom: '0.25rem' }}>Generated</div>
            <div style={{ fontWeight: '600' }}>{new Date(chartData.metadata.calculated_on).toLocaleDateString()}</div>
          </div>
          <div style={{
            backgroundColor: 'rgba(255, 255, 255, 0.1)',
            padding: '0.75rem',
            borderRadius: '0.5rem',
            textAlign: 'center'
          }}>
            <div style={{ opacity: 0.8, marginBottom: '0.25rem' }}>System</div>
            <div style={{ fontWeight: '600' }}>{chartData.metadata.software}</div>
          </div>
          <div style={{
            backgroundColor: 'rgba(255, 255, 255, 0.1)',
            padding: '0.75rem',
            borderRadius: '0.5rem',
            textAlign: 'center'
          }}>
            <div style={{ opacity: 0.8, marginBottom: '0.25rem' }}>Charts</div>
            <div style={{ fontWeight: '600' }}>{Object.keys(chartData.charts.other_vargas).length + 3} Total</div>
          </div>
        </div>
      </div>

      {/* Enhanced Panchanga Section */}
      <div style={{
        backgroundColor: 'white',
        borderRadius: '1.5rem',
        boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
        marginBottom: '1.5rem',
        overflow: 'hidden'
      }}>
        <button
          onClick={() => toggleSection('panchanga')}
          style={{
            width: '100%',
            padding: '1.5rem 2rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            backgroundColor: expandedSections.has('panchanga') ? '#f8fafc' : 'white',
            border: 'none',
            cursor: 'pointer',
            transition: 'all 0.2s'
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.backgroundColor = '#f8fafc';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.backgroundColor = expandedSections.has('panchanga') ? '#f8fafc' : 'white';
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
            <div style={{
              width: '3rem',
              height: '3rem',
              backgroundColor: '#fef3c7',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '1.5rem'
            }}>📅</div>
            <div style={{ textAlign: 'left' }}>
              <h2 style={{
                fontSize: '1.5rem',
                fontWeight: '700',
                margin: 0,
                color: '#1f2937'
              }}>Panchanga - Daily Almanac</h2>
              <p style={{
                fontSize: '0.875rem',
                color: '#6b7280',
                margin: 0,
                marginTop: '0.25rem'
              }}>Sacred timing elements for your birth moment</p>
            </div>
          </div>
          <div style={{ color: '#6b7280' }}>
            {expandedSections.has('panchanga') ? <ChevronDown size={20} /> : <ChevronRight size={20} />}
          </div>
        </button>
        
        {expandedSections.has('panchanga') && (
          <div style={{ padding: '0 2rem 2rem' }}>
            <div style={{
              display: 'grid',
              gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))',
              gap: '1.5rem',
              marginBottom: '2rem'
            }}>
              <Tooltip text="Tithi: Lunar day phase\nEach tithi has specific qualities and is favorable for different activities">
                <div style={{
                  background: 'linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%)',
                  padding: '1.25rem',
                  borderRadius: '1rem',
                  border: '1px solid #93c5fd',
                  textAlign: 'center'
                }}>
                  <div style={{
                    fontSize: '2rem',
                    marginBottom: '0.5rem'
                  }}>🌙</div>
                  <div style={{
                    fontSize: '0.75rem',
                    color: '#1e40af',
                    marginBottom: '0.5rem',
                    fontWeight: '600',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em'
                  }}>Tithi</div>
                  <div style={{
                    fontWeight: 'bold',
                    color: '#1e3a8a',
                    fontSize: '1rem'
                  }}>{chartData.panchanga.tithi}</div>
                </div>
              </Tooltip>
              
              <Tooltip text="Birth Nakshatra: Your lunar mansion\nReveals core personality traits and spiritual path">
                <div style={{
                  background: 'linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%)',
                  padding: '1.25rem',
                  borderRadius: '1rem',
                  border: '1px solid #86efac',
                  textAlign: 'center'
                }}>
                  <div style={{
                    fontSize: '2rem',
                    marginBottom: '0.5rem'
                  }}>⭐</div>
                  <div style={{
                    fontSize: '0.75rem',
                    color: '#166534',
                    marginBottom: '0.5rem',
                    fontWeight: '600',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em'
                  }}>Nakshatra</div>
                  <div style={{
                    fontWeight: 'bold',
                    color: '#14532d',
                    fontSize: '1rem'
                  }}>{chartData.panchanga.nakshatra}</div>
                </div>
              </Tooltip>
              
              <Tooltip text="Yoga: Auspicious combination\nSpecial planetary alignments creating favorable conditions">
                <div style={{
                  background: 'linear-gradient(135deg, #fef3c7 0%, #fde68a 100%)',
                  padding: '1.25rem',
                  borderRadius: '1rem',
                  border: '1px solid #f59e0b',
                  textAlign: 'center'
                }}>
                  <div style={{
                    fontSize: '2rem',
                    marginBottom: '0.5rem'
                  }}>🧘</div>
                  <div style={{
                    fontSize: '0.75rem',
                    color: '#92400e',
                    marginBottom: '0.5rem',
                    fontWeight: '600',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em'
                  }}>Yoga</div>
                  <div style={{
                    fontWeight: 'bold',
                    color: '#78350f',
                    fontSize: '1rem'
                  }}>{chartData.panchanga.yoga}</div>
                </div>
              </Tooltip>
              
              <Tooltip text="Karana: Half of a Tithi\nInfluences the energy quality of activities">
                <div style={{
                  background: 'linear-gradient(135deg, #f3e8ff 0%, #e9d5ff 100%)',
                  padding: '1.25rem',
                  borderRadius: '1rem',
                  border: '1px solid #c084fc',
                  textAlign: 'center'
                }}>
                  <div style={{
                    fontSize: '2rem',
                    marginBottom: '0.5rem'
                  }}>⚡</div>
                  <div style={{
                    fontSize: '0.75rem',
                    color: '#7c3aed',
                    marginBottom: '0.5rem',
                    fontWeight: '600',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em'
                  }}>Karana</div>
                  <div style={{
                    fontWeight: 'bold',
                    color: '#5b21b6',
                    fontSize: '1rem'
                  }}>{chartData.panchanga.karana}</div>
                </div>
              </Tooltip>
              
              <Tooltip text="Vara: Day of the week\nEach day is ruled by a specific planet">
                <div style={{
                  background: 'linear-gradient(135deg, #fef7ff 0%, #f5f3ff 100%)',
                  padding: '1.25rem',
                  borderRadius: '1rem',
                  border: '1px solid #a78bfa',
                  textAlign: 'center'
                }}>
                  <div style={{
                    fontSize: '2rem',
                    marginBottom: '0.5rem'
                  }}>🗓️</div>
                  <div style={{
                    fontSize: '0.75rem',
                    color: '#6d28d9',
                    marginBottom: '0.5rem',
                    fontWeight: '600',
                    textTransform: 'uppercase',
                    letterSpacing: '0.05em'
                  }}>Vara</div>
                  <div style={{
                    fontWeight: 'bold',
                    color: '#581c87',
                    fontSize: '1rem'
                  }}>{chartData.panchanga.vara}</div>
                </div>
              </Tooltip>
            </div>
            {/* Timing Information */}
            <div style={{
              backgroundColor: '#f8fafc',
              borderRadius: '1rem',
              padding: '1.5rem',
              border: '1px solid #e2e8f0'
            }}>
              <h3 style={{
                fontSize: '1.125rem',
                fontWeight: '600',
                marginBottom: '1rem',
                color: '#374151',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
              }}>
                <span>⏰</span> Daily Timing Details
              </h3>
              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
                gap: '1rem',
                fontSize: '0.875rem'
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ color: '#6b7280' }}>🌅 Sunrise:</span>
                  <span style={{ fontWeight: '600', color: '#059669' }}>{chartData.panchanga.sunrise}</span>
                </div>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                  <span style={{ color: '#6b7280' }}>🌇 Sunset:</span>
                  <span style={{ fontWeight: '600', color: '#ea580c' }}>{chartData.panchanga.sunset}</span>
                </div>
                <Tooltip text="Rahukala: Inauspicious time period\nTraditionally avoided for important activities">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ color: '#6b7280' }}>⚠️ Rahukala:</span>
                    <span style={{ fontWeight: '600', color: '#dc2626' }}>{chartData.panchanga.rahukala}</span>
                  </div>
                </Tooltip>
                <Tooltip text="Gulikakala: Another inauspicious period\nAssociated with obstacles and delays">
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                    <span style={{ color: '#6b7280' }}>🚫 Gulikakala:</span>
                    <span style={{ fontWeight: '600', color: '#dc2626' }}>{chartData.panchanga.gulikakala}</span>
                  </div>
                </Tooltip>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Charts Section */}
      <div className="bg-white rounded-lg shadow-lg">
        <button
          onClick={() => toggleSection('charts')}
          className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50"
        >
          <div className="flex items-center gap-3">
            {getSectionIcon('charts')}
            <h2 className="text-xl font-semibold">Divisional Charts</h2>
          </div>
          {expandedSections.has('charts') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
        </button>
        
        {expandedSections.has('charts') && (
          <div className="px-6 pb-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* D1 Rashi Chart */}
              <div className="border rounded-lg p-4">
                <h3 className="font-semibold mb-2">D1 - Rashi (Birth Chart)</h3>
                <p className="text-sm text-gray-600 mb-3">{chartData.charts.d1_rashi.description}</p>
                <div className="text-sm">
                  <p><strong>Ascendant:</strong> {chartData.charts.d1_rashi.ascendant.toFixed(2)}° {chartData.charts.d1_rashi.ascendant_sign}</p>
                  <p><strong>Planets:</strong> {chartData.charts.d1_rashi.planets.length}</p>
                </div>
                <div className="mt-3 space-y-1 max-h-40 overflow-y-auto">
                  {chartData.charts.d1_rashi.planets.map((planet) => (
                    <div key={getPlanetName(planet as any)} className="flex justify-between text-xs">
                      <span className={planet.is_retrograde ? 'text-red-600' : ''}>
                        {getPlanetName(planet as any)}{planet.is_retrograde && ' (R)'}
                      </span>
                      <span>{planet.longitude_in_rashi.toFixed(1)}° {getSignName(planet as any)}</span>
                      <span className="text-gray-500">H{planet.house}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* D9 Navamsa Chart */}
              <div className="border rounded-lg p-4">
                <h3 className="font-semibold mb-2">D9 - Navamsa</h3>
                <p className="text-sm text-gray-600 mb-3">{chartData.charts.d9_navamsa.description}</p>
                <div className="text-sm">
                  <p><strong>Ascendant:</strong> {chartData.charts.d9_navamsa.ascendant.toFixed(2)}° {chartData.charts.d9_navamsa.ascendant_sign}</p>
                </div>
                <div className="mt-3 space-y-1 max-h-40 overflow-y-auto">
                  {chartData.charts.d9_navamsa.planets.map((planet) => (
                    <div key={getPlanetName(planet as any)} className="flex justify-between text-xs">
                      <span className={planet.is_retrograde ? 'text-red-600' : ''}>
                        {getPlanetName(planet as any)}{planet.is_retrograde && ' (R)'}
                      </span>
                      <span>{planet.longitude_in_rashi.toFixed(1)}° {getSignName(planet as any)}</span>
                      <span className="text-gray-500">H{planet.house}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* D10 Dasamsa Chart */}
              <div className="border rounded-lg p-4">
                <h3 className="font-semibold mb-2">D10 - Dasamsa (Career)</h3>
                <p className="text-sm text-gray-600 mb-3">{chartData.charts.d10_dasamsa.description}</p>
                <div className="text-sm">
                  <p><strong>Ascendant:</strong> {chartData.charts.d10_dasamsa.ascendant.toFixed(2)}° {chartData.charts.d10_dasamsa.ascendant_sign}</p>
                </div>
                <div className="mt-3 space-y-1 max-h-40 overflow-y-auto">
                  {chartData.charts.d10_dasamsa.planets.map((planet) => (
                    <div key={getPlanetName(planet as any)} className="flex justify-between text-xs">
                      <span className={planet.is_retrograde ? 'text-red-600' : ''}>
                        {getPlanetName(planet as any)}{planet.is_retrograde && ' (R)'}
                      </span>
                      <span>{planet.longitude_in_rashi.toFixed(1)}° {getSignName(planet as any)}</span>
                      <span className="text-gray-500">H{planet.house}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Other Vargas Summary */}
              <div className="border rounded-lg p-4">
                <h3 className="font-semibold mb-2">Other Divisional Charts</h3>
                <div className="space-y-2 text-sm">
                  {Object.entries(chartData.charts.other_vargas).map(([key, chart]) => (
                    <div key={key} className="flex justify-between">
                      <span className="capitalize">{key.replace('d', 'D')}</span>
                      <span className="text-gray-600">{chart.description}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Planetary Strengths */}
      <div className="bg-white rounded-lg shadow-lg">
        <button
          onClick={() => toggleSection('strengths')}
          className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50"
        >
          <div className="flex items-center gap-3">
            {getSectionIcon('strengths')}
            <h2 className="text-xl font-semibold">Planetary Strengths (Shadbala)</h2>
          </div>
          {expandedSections.has('strengths') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
        </button>
        
        {expandedSections.has('strengths') && (
          <div className="px-6 pb-6">
            <ShadbalaDisplay planets={chartData.shadbala.planets} />
          </div>
        )}
      </div>

      {/* Ashtakavarga */}
      <div className="bg-white rounded-lg shadow-lg">
        <button
          onClick={() => toggleSection('ashtakavarga')}
          className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50"
        >
          <div className="flex items-center gap-3">
            <TrendingUp className="w-5 h-5" />
            <h2 className="text-xl font-semibold">Ashtakavarga (House Strengths)</h2>
          </div>
          {expandedSections.has('ashtakavarga') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
        </button>
        
        {expandedSections.has('ashtakavarga') && (
          <div className="px-6 pb-6">
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
              {chartData.ashtakavarga.summary.sarvashtakavarga.map((house) => (
                <div key={house.house} className="border rounded-lg p-3 text-center">
                  <div className="text-lg font-bold">House {house.house}</div>
                  <div className="text-2xl font-bold text-blue-600 my-1">{house.score}</div>
                  <div className="text-xs text-gray-600">{house.interpretation}</div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Karakamsha Chart */}
      {/* Debug: Check if karakamsha exists */}
      {chartData.charts.karakamsha ? (
        <KarakamshaDisplay karakamshaData={chartData.charts.karakamsha} />
      ) : (
        <div style={{
          padding: '2rem',
          backgroundColor: '#fee2e2',
          borderRadius: '1rem',
          border: '2px solid #fecaca',
          marginBottom: '2rem'
        }}>
          <h3 style={{ color: '#991b1b', marginBottom: '0.5rem' }}>⚠️ Karakamsha Chart Not Available</h3>
          <p style={{ color: '#dc2626', fontSize: '0.875rem' }}>
            Backend did not return Karakamsha data. This may indicate a calculation error.
          </p>
        </div>
      )}

      {/* Comprehensive Dasha Display */}
      <DashaDisplay
        moonLongitude={chartData.charts.d1_rashi.planets.find((p: PlanetInChart) => getPlanetName(p as any) === 'Moon')?.longitude || 0}
        ascendantLongitude={chartData.charts.d1_rashi.ascendant}
        planetaryPositions={chartData.charts.d1_rashi.planets.reduce((acc: any, planet: PlanetInChart) => {
          acc[getPlanetName(planet as any)] = { longitude: planet.longitude };
          return acc;
        }, {})}
        birthDatetime={`${chartData.metadata.birth.date}T${chartData.metadata.birth.time}:00`}
      />

      {/* Yogas */}
      <div className="bg-white rounded-lg shadow-lg">
        <button
          onClick={() => toggleSection('yogas')}
          className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50"
        >
          <div className="flex items-center gap-3">
            {getSectionIcon('yogas')}
            <h2 className="text-xl font-semibold">Planetary Yogas ({chartData.yogas.length})</h2>
          </div>
          {expandedSections.has('yogas') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
        </button>
        
        {expandedSections.has('yogas') && (
          <div className="px-6 pb-6">
            <div className="grid gap-4">
              {chartData.yogas.map((yoga, index) => (
                <div key={index} className="border rounded-lg p-4">
                  <div className="flex justify-between items-start mb-2">
                    <div>
                      <h3 className="font-semibold">{yoga.name}</h3>
                      <span className="text-sm text-gray-600">{yoga.type}</span>
                    </div>
                    <span className={`px-2 py-1 text-xs text-white rounded ${getYogaStrengthColor(yoga.strength)}`}>
                      {yoga.strength}
                    </span>
                  </div>
                  <p className="text-sm text-gray-700 mb-2">{yoga.description}</p>
                  <p className="text-sm text-blue-700">{yoga.effects}</p>
                  <div className="mt-2 flex flex-wrap gap-2 text-xs">
                    <span className="text-gray-600">Planets:</span>
                    {yoga.planets_involved.map((planet, i) => (
                      <span key={i} className="bg-blue-100 text-blue-800 px-2 py-1 rounded">{planet}</span>
                    ))}
                    <span className="text-gray-600 ml-2">Houses:</span>
                    {yoga.houses_involved.map((house, i) => (
                      <span key={i} className="bg-green-100 text-green-800 px-2 py-1 rounded">H{house}</span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Bhava Chart */}
      <div className="bg-white rounded-lg shadow-lg">
        <button
          onClick={() => toggleSection('bhava')}
          className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50"
        >
          <div className="flex items-center gap-3">
            <Star className="w-5 h-5" />
            <h2 className="text-xl font-semibold">Bhava Chart (House-Based Analysis)</h2>
          </div>
          {expandedSections.has('bhava') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
        </button>
        
        {expandedSections.has('bhava') && (
          <div className="px-6 pb-6">
            <BhavaChartDisplay 
              ascendantDegree={chartData.charts.d1_rashi.ascendant}
              planets={chartData.charts.d1_rashi.planets}
            />
          </div>
        )}
      </div>

      {/* Mrityu Bhaga */}
      <div className="bg-white rounded-lg shadow-lg">
        <button
          onClick={() => toggleSection('mrityu')}
          className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50"
        >
          <div className="flex items-center gap-3">
            <Star className="w-5 h-5" />
            <h2 className="text-xl font-semibold">Mrityu Bhaga (Degree of Death Analysis)</h2>
          </div>
          {expandedSections.has('mrityu') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
        </button>
        
        {expandedSections.has('mrityu') && (
          <div className="px-6 pb-6">
            <MrityuBhagaDisplay planets={chartData.charts.d1_rashi.planets} />
          </div>
        )}
      </div>

      {/* Brigu Utilities */}
      {chartData.brigu_utilities && (
        <div className="bg-white rounded-lg shadow-lg">
          <button
            onClick={() => toggleSection('brigu')}
            className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50"
          >
            <div className="flex items-center gap-3">
              <Star className="w-5 h-5" />
              <h2 className="text-xl font-semibold">Brigu Utilities (Age Cycles & Planet Chains)</h2>
            </div>
            {expandedSections.has('brigu') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
          </button>
          
          {expandedSections.has('brigu') && (
            <div className="px-6 pb-6">
              <BriguUtilitiesDisplay briguData={chartData.brigu_utilities} />
            </div>
          )}
        </div>
      )}

      {/* Varshaphal */}
      {chartData.varshaphal && (
        <div id="varshaphal-section" className="bg-white rounded-lg shadow-lg">
          <button
            onClick={() => toggleSection('varshaphal')}
            className="w-full px-6 py-4 flex items-center justify-between hover:bg-gray-50"
          >
            <div className="flex items-center gap-3">
              <Calendar className="w-5 h-5" />
              <h2 className="text-xl font-semibold">Varshaphal (Annual Chart {chartData.varshaphal.year}) ✨</h2>
            </div>
            {expandedSections.has('varshaphal') ? <ChevronDown className="w-5 h-5" /> : <ChevronRight className="w-5 h-5" />}
          </button>
          
          {expandedSections.has('varshaphal') && (
            <div className="px-6 pb-6">
              <VarshaphalDisplay varshaphalData={chartData.varshaphal} />
            </div>
          )}
        </div>
      )}

      {/* AI Guidance */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
        <div className="flex items-center gap-2 mb-4">
          <FileJson className="w-5 h-5 text-blue-600" />
          <h2 className="text-lg font-semibold text-blue-900">AI Integration Guide</h2>
        </div>
        <div className="space-y-2">
          {chartData.ai_guidance.map((guidance, index) => (
            <div key={index} className="text-sm text-blue-800 flex items-start gap-2">
              <span className="text-blue-400 mt-1">•</span>
              <span>{guidance}</span>
            </div>
          ))}
        </div>
        <div className="mt-4 p-3 bg-white rounded border">
          <div className="text-sm text-gray-600">
            <strong>JSON File Benefits:</strong> The downloaded JSON contains all calculations, making it perfect for:
            AI analysis, backup/archival, offline research, integration with other tools, and feeding into Claude, GPT, or custom AI systems.
          </div>
        </div>
      </div>
    </div>
  );
};

export default ComprehensiveChart;