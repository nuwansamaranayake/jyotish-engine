/**
 * Enhanced Chart Display Component
 * 
 * Shows birth chart information with improved user-friendly design
 * Features: Better visual hierarchy, tooltips, explanations, and responsive design
 */

import { useState } from 'react';
import type { ChartResponse } from '../types/chart.types';
import { PLANET_SYMBOLS, RASHI_SYMBOLS, RASHI_NAMES } from '../types/chart.types';
import DashaTimeline from './DashaTimeline';
import DivisionalCharts from './DivisionalCharts';

interface ChartDisplayProps {
  birthData: ChartResponse;
}

export default function ChartDisplay({ birthData }: ChartDisplayProps) {
  const [showTooltips, setShowTooltips] = useState(false);
  const [activeSection, setActiveSection] = useState<string | null>(null);
  // Format date and time preserving the original input
  // The birth_datetime from backend is stored in the birth_data object
  const formatDateTime = () => {
    // The birth_datetime is in ISO format but represents the LOCAL birth time
    // We should display it as-is without timezone conversion
    const dtStr = birthData.birth_data.birth_datetime;
    
    // Parse the ISO string without timezone conversion
    const match = dtStr.match(/(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/);
    if (match) {
      const [, year, month, day, hour, minute] = match;
      const date = new Date(parseInt(year), parseInt(month) - 1, parseInt(day));
      const dateStr = date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
      });
      
      // Format time in 12-hour format
      const hr = parseInt(hour);
      const displayHour = hr === 0 ? 12 : hr > 12 ? hr - 12 : hr;
      const ampm = hr >= 12 ? 'PM' : 'AM';
      const timeStr = `${displayHour.toString().padStart(2, '0')}:${minute} ${ampm}`;
      
      return { dateStr, timeStr };
    }
    
    // Fallback
    return { dateStr: dtStr, timeStr: '' };
  };

  const formatDegrees = (degrees: number) => {
    const deg = Math.floor(degrees);
    const min = Math.floor((degrees - deg) * 60);
    const sec = Math.floor(((degrees - deg) * 60 - min) * 60);
    return `${deg}° ${min}' ${sec}"`;
  };

  const getHouseSystemName = (code: string) => {
    const systems: { [key: string]: string } = {
      'W': 'Whole Sign',
      'E': 'Equal House',
      'P': 'Placidus',
    };
    return systems[code] || code;
  };

  // Tooltip component for explanations
  const Tooltip = ({ text, children }: { text: string; children: React.ReactNode }) => (
    <div style={{ position: 'relative', display: 'inline-block' }}>
      {children}
      {showTooltips && (
        <div style={{
          position: 'absolute',
          bottom: '100%',
          left: '50%',
          transform: 'translateX(-50%)',
          backgroundColor: '#1f2937',
          color: 'white',
          padding: '0.5rem',
          borderRadius: '0.375rem',
          fontSize: '0.75rem',
          whiteSpace: 'nowrap',
          zIndex: 10,
          marginBottom: '0.25rem',
        }}>
          {text}
        </div>
      )}
    </div>
  );

  return (
    <div style={{
      marginTop: '2rem',
      maxWidth: '1200px',
      margin: '2rem auto',
      padding: '0 1rem',
    }}>
      {/* Help Toggle */}
      <div style={{ 
        textAlign: 'center', 
        marginBottom: '2rem',
        padding: '1rem',
        backgroundColor: '#f8fafc',
        borderRadius: '0.75rem',
        border: '1px solid #e2e8f0'
      }}>
        <button
          onClick={() => setShowTooltips(!showTooltips)}
          style={{
            padding: '0.5rem 1rem',
            backgroundColor: showTooltips ? '#3b82f6' : '#e5e7eb',
            color: showTooltips ? 'white' : '#6b7280',
            border: 'none',
            borderRadius: '0.375rem',
            fontSize: '0.875rem',
            fontWeight: '500',
            cursor: 'pointer',
            transition: 'all 0.2s',
          }}
          onMouseEnter={(e) => {
            e.currentTarget.style.transform = 'scale(1.05)';
          }}
          onMouseLeave={(e) => {
            e.currentTarget.style.transform = 'scale(1)';
          }}
        >
          {showTooltips ? '🔍 Hide Explanations' : '❓ Show Explanations'}
        </button>
        <p style={{ 
          fontSize: '0.75rem', 
          color: '#6b7280', 
          marginTop: '0.5rem',
          margin: 0
        }}>
          {showTooltips ? 'Hover over terms to see explanations' : 'Click above to learn about astrological terms'}
        </p>
      </div>

      {/* Enhanced Main Container */}
      <div style={{
        backgroundColor: 'white',
        borderRadius: '1.5rem',
        boxShadow: '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)',
        overflow: 'hidden',
        border: '1px solid #e5e7eb'
      }}>
        {/* Enhanced Header with Gradient Background */}
        <div style={{ 
          background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
          color: 'white',
          padding: '3rem 2rem',
          textAlign: 'center'
        }}>
          <div style={{ 
            fontSize: '3rem', 
            marginBottom: '1rem'
          }}>✨</div>
          <h1 style={{ 
            fontSize: '2.5rem', 
            fontWeight: 'bold', 
            marginBottom: '1rem',
            margin: 0
          }}>
            Your Vedic Birth Chart
          </h1>
          <div style={{ 
            fontSize: '1.5rem', 
            fontWeight: '600',
            marginBottom: '0.5rem'
          }}>
            {birthData.birth_data.name}
          </div>
          <div style={{ 
            fontSize: '1rem', 
            opacity: 0.9,
            marginBottom: '1rem'
          }}>
            A complete astrological analysis of your cosmic blueprint
          </div>
          <div style={{ 
            fontSize: '0.75rem', 
            opacity: 0.7
          }}>
            Chart ID: {birthData.chart_id}
          </div>
        </div>

        {/* Quick Summary Bar */}
        <div style={{
          padding: '1.5rem 2rem',
          backgroundColor: '#f8fafc',
          borderBottom: '1px solid #e5e7eb',
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '1rem',
          textAlign: 'center'
        }}>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Rising Sign (Ascendant)</div>
            <div style={{ fontSize: '1.125rem', fontWeight: 'bold', color: '#1f2937', marginTop: '0.25rem' }}>
              {(() => {
                const ascendant = birthData.planetary_positions.Ascendant;
                if (ascendant) {
                  const rashiName = ascendant.rashi.rashi_name;
                  const symbol = RASHI_SYMBOLS[rashiName];
                  return `${symbol} ${rashiName}`;
                } else {
                  const rashiNum = Math.floor(birthData.ascendant / 30);
                  const rashiName = RASHI_NAMES[rashiNum];
                  const symbol = RASHI_SYMBOLS[rashiName];
                  return `${symbol} ${rashiName}`;
                }
              })()}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#6b7280', marginTop: '0.25rem' }}>
              {(() => {
                const ascendant = birthData.planetary_positions.Ascendant;
                if (ascendant && ascendant.nakshatra) {
                  return `${ascendant.nakshatra.name} Pada ${ascendant.nakshatra.pada}`;
                }
                return '';
              })()}
            </div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Moon Sign</div>
            <div style={{ fontSize: '1.125rem', fontWeight: 'bold', color: '#1f2937', marginTop: '0.25rem' }}>
              {(() => {
                const moon = birthData.planetary_positions.Moon;
                if (moon) {
                  const rashiName = moon.rashi.rashi_name;
                  const symbol = RASHI_SYMBOLS[rashiName];
                  return `${symbol} ${rashiName}`;
                }
                return 'N/A';
              })()}
            </div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#6b7280', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Birth Location</div>
            <div style={{ fontSize: '1.125rem', fontWeight: 'bold', color: '#1f2937', marginTop: '0.25rem' }}>
              {birthData.birth_data.location_name}
            </div>
          </div>
        </div>

        {/* Birth Details Section */}
        <div style={{
          padding: '2rem',
          borderBottom: '1px solid #e5e7eb',
        }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            marginBottom: '1.5rem'
          }}>
            <div style={{
              width: '3rem',
              height: '3rem',
              backgroundColor: '#dbeafe',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '1.5rem',
              marginRight: '1rem'
            }}>📋</div>
            <div>
              <h3 style={{ 
                fontSize: '1.5rem', 
                fontWeight: 'bold', 
                margin: 0,
                color: '#1f2937',
              }}>
                Birth Information
              </h3>
              <p style={{
                fontSize: '0.875rem',
                color: '#6b7280',
                margin: 0,
                marginTop: '0.25rem'
              }}>
                Essential details used for your chart calculation
              </p>
            </div>
          </div>
        
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', 
            gap: '1.5rem',
          }}>
            <div style={{
              padding: '1.25rem',
              backgroundColor: '#f8fafc',
              borderRadius: '0.75rem',
              border: '1px solid #e2e8f0'
            }}>
              <div style={{ 
                display: 'flex', 
                alignItems: 'center',
                marginBottom: '0.75rem'
              }}>
                <span style={{ fontSize: '1.25rem', marginRight: '0.5rem' }}>📅</span>
                <strong style={{ color: '#374151', fontSize: '0.875rem' }}>Date & Time</strong>
              </div>
              <div style={{ color: '#1f2937', fontSize: '1rem', fontWeight: '600' }}>
                {(() => {
                  const { dateStr, timeStr } = formatDateTime();
                  return `${dateStr} at ${timeStr}`;
                })()}
              </div>
            </div>
          
            <Tooltip text="Your Rising Sign - the zodiac sign that was rising on the eastern horizon at your birth time">
              <div style={{
                padding: '1.25rem',
                backgroundColor: '#fef3c7',
                borderRadius: '0.75rem',
                border: '1px solid #fbbf24'
              }}>
                <div style={{ 
                  display: 'flex', 
                  alignItems: 'center',
                  marginBottom: '0.75rem'
                }}>
                  <span style={{ fontSize: '1.25rem', marginRight: '0.5rem' }}>🌅</span>
                  <strong style={{ color: '#92400e', fontSize: '0.875rem' }}>Ascendant (Rising Sign)</strong>
                </div>
                <div style={{ color: '#78350f', fontSize: '1rem', fontWeight: '600' }}>
                  {(() => {
                    const ascendant = birthData.planetary_positions.Ascendant;
                    if (ascendant) {
                      const rashiName = ascendant.rashi.rashi_name;
                      const symbol = RASHI_SYMBOLS[rashiName];
                      const degrees = ascendant.longitude_in_rashi;
                      return `${symbol} ${rashiName} - ${formatDegrees(degrees)}`;
                    } else {
                      const rashiNum = Math.floor(birthData.ascendant / 30);
                      const rashiName = RASHI_NAMES[rashiNum];
                      const symbol = RASHI_SYMBOLS[rashiName];
                      const degrees = birthData.ascendant % 30;
                      return `${symbol} ${rashiName} - ${formatDegrees(degrees)}`;
                    }
                  })()}
                </div>
              </div>
            </Tooltip>
          
            <div style={{
              padding: '1.25rem',
              backgroundColor: '#ecfdf5',
              borderRadius: '0.75rem',
              border: '1px solid #6ee7b7'
            }}>
              <div style={{ 
                display: 'flex', 
                alignItems: 'center',
                marginBottom: '0.75rem'
              }}>
                <span style={{ fontSize: '1.25rem', marginRight: '0.5rem' }}>📍</span>
                <strong style={{ color: '#065f46', fontSize: '0.875rem' }}>Birth Location</strong>
              </div>
              <div style={{ color: '#047857', fontSize: '1rem', fontWeight: '600', marginBottom: '0.5rem' }}>
                {birthData.birth_data.location_name}
              </div>
              <div style={{ color: '#059669', fontSize: '0.875rem' }}>
                {birthData.birth_data.latitude.toFixed(4)}°N, {birthData.birth_data.longitude.toFixed(4)}°E
              </div>
            </div>
          
            <div style={{
              padding: '1.25rem',
              backgroundColor: '#f0f9ff',
              borderRadius: '0.75rem',
              border: '1px solid #7dd3fc'
            }}>
              <div style={{ 
                display: 'flex', 
                alignItems: 'center',
                marginBottom: '0.75rem'
              }}>
                <span style={{ fontSize: '1.25rem', marginRight: '0.5rem' }}>🕐</span>
                <strong style={{ color: '#0c4a6e', fontSize: '0.875rem' }}>Timezone</strong>
              </div>
              <div style={{ color: '#075985', fontSize: '1rem', fontWeight: '600' }}>
                {birthData.birth_data.timezone}
              </div>
            </div>
          </div>
        </div>

        {/* Calculation Settings Section */}
        <div style={{
          padding: '2rem',
          borderBottom: '1px solid #e5e7eb',
          backgroundColor: '#fafafa'
        }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            marginBottom: '1.5rem'
          }}>
            <div style={{
              width: '3rem',
              height: '3rem',
              backgroundColor: '#f3e8ff',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '1.5rem',
              marginRight: '1rem'
            }}>⚙️</div>
            <div>
              <h3 style={{ 
                fontSize: '1.5rem', 
                fontWeight: 'bold', 
                margin: 0,
                color: '#1f2937',
              }}>
                Calculation Settings
              </h3>
              <p style={{
                fontSize: '0.875rem',
                color: '#6b7280',
                margin: 0,
                marginTop: '0.25rem'
              }}>
                Astrological system and parameters used
              </p>
            </div>
          </div>
        
          <div style={{ 
            display: 'grid', 
            gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', 
            gap: '1.5rem',
          }}>
            <Tooltip text="The reference point for measuring planetary positions - Lahiri Ayanamsa is most commonly used">
              <div style={{
                padding: '1.25rem',
                backgroundColor: '#fef7ff',
                borderRadius: '0.75rem',
                border: '1px solid #d8b4fe'
              }}>
                <div style={{ 
                  display: 'flex', 
                  alignItems: 'center',
                  marginBottom: '0.75rem'
                }}>
                  <span style={{ fontSize: '1.25rem', marginRight: '0.5rem' }}>🌌</span>
                  <strong style={{ color: '#7c3aed', fontSize: '0.875rem' }}>Ayanamsa</strong>
                </div>
                <div style={{ color: '#6b21a8', fontSize: '1rem', fontWeight: '600' }}>
                  {birthData.birth_data.ayanamsa_type}
                </div>
              </div>
            </Tooltip>
            
            <Tooltip text="The method used to calculate house divisions - Whole Sign is traditional Vedic system">
              <div style={{
                padding: '1.25rem',
                backgroundColor: '#fff7ed',
                borderRadius: '0.75rem',
                border: '1px solid #fed7aa'
              }}>
                <div style={{ 
                  display: 'flex', 
                  alignItems: 'center',
                  marginBottom: '0.75rem'
                }}>
                  <span style={{ fontSize: '1.25rem', marginRight: '0.5rem' }}>🏠</span>
                  <strong style={{ color: '#c2410c', fontSize: '0.875rem' }}>House System</strong>
                </div>
                <div style={{ color: '#9a3412', fontSize: '1rem', fontWeight: '600' }}>
                  {getHouseSystemName(birthData.birth_data.house_system || 'W')}
                </div>
              </div>
            </Tooltip>
          </div>
        </div>

        {/* Enhanced Chart Table Section */}
        <div style={{
          padding: '2rem',
          borderBottom: '1px solid #e5e7eb',
        }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            marginBottom: '2rem'
          }}>
            <div style={{
              width: '3rem',
              height: '3rem',
              backgroundColor: '#dbeafe',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontSize: '1.5rem',
              marginRight: '1rem'
            }}>🪐</div>
            <div>
              <h3 style={{ 
                fontSize: '1.5rem', 
                fontWeight: 'bold', 
                margin: 0,
                color: '#1f2937',
              }}>
                D1 - Rashi Chart (Birth Chart)
              </h3>
              <p style={{
                fontSize: '0.875rem',
                color: '#6b7280',
                margin: 0,
                marginTop: '0.25rem'
              }}>
                Main birth chart showing planetary positions in zodiac signs
              </p>
            </div>
          </div>
        
          <div style={{ 
            overflowX: 'auto',
            borderRadius: '0.75rem',
            border: '1px solid #e5e7eb'
          }}>
            <table style={{ 
              width: '100%', 
              borderCollapse: 'collapse',
              fontSize: '0.875rem',
              backgroundColor: 'white'
            }}>
              <thead>
                <tr style={{ 
                  backgroundColor: '#f8fafc',
                  borderBottom: '2px solid #e5e7eb' 
                }}>
                  <th style={{ 
                    padding: '1rem', 
                    textAlign: 'left', 
                    color: '#374151',
                    fontWeight: '600',
                    fontSize: '0.875rem',
                    minWidth: '120px'
                  }}>Planet</th>
                  <th style={{ 
                    padding: '1rem', 
                    textAlign: 'left', 
                    color: '#374151',
                    fontWeight: '600',
                    fontSize: '0.875rem',
                    minWidth: '120px'
                  }}>Sign</th>
                  <th style={{ 
                    padding: '1rem', 
                    textAlign: 'center', 
                    color: '#374151',
                    fontWeight: '600',
                    fontSize: '0.875rem',
                    minWidth: '100px'
                  }}>Degree</th>
                  <th style={{ 
                    padding: '1rem', 
                    textAlign: 'left', 
                    color: '#374151',
                    fontWeight: '600',
                    fontSize: '0.875rem',
                    minWidth: '120px'
                  }}>Nakshatra</th>
                  <th style={{ 
                    padding: '1rem', 
                    textAlign: 'center', 
                    color: '#374151',
                    fontWeight: '600',
                    fontSize: '0.875rem',
                    minWidth: '60px'
                  }}>Pada</th>
                  <th style={{ 
                    padding: '1rem', 
                    textAlign: 'left', 
                    color: '#374151',
                    fontWeight: '600',
                    fontSize: '0.875rem',
                    minWidth: '100px'
                  }}>Dignity</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(birthData.planetary_positions)
                  .sort(([a], [b]) => {
                    // Custom sort order: Ascendant first, then traditional planetary order
                    const order = ['Ascendant', 'Sun', 'Moon', 'Mars', 'Mercury', 'Jupiter', 'Venus', 'Saturn', 'Rahu', 'Ketu'];
                    return order.indexOf(a) - order.indexOf(b);
                  })
                  .map(([planetName, position]) => (
                  <tr key={planetName} style={{ 
                    borderBottom: '1px solid #f3f4f6',
                    transition: 'background-color 0.2s'
                  }}
                    onMouseEnter={(e) => e.currentTarget.style.backgroundColor = '#f8fafc'}
                    onMouseLeave={(e) => e.currentTarget.style.backgroundColor = 'transparent'}
                  >
                    {/* Planet Name Column */}
                    <td style={{ 
                      padding: '1rem', 
                      fontWeight: '600',
                      borderRight: '1px solid #f3f4f6'
                    }}>
                      <div style={{ display: 'flex', alignItems: 'center' }}>
                        <span style={{ 
                          fontSize: '1.25rem',
                          marginRight: '0.75rem',
                          color: PLANET_SYMBOLS[planetName]?.color || '#1f2937'
                        }}>
                          {PLANET_SYMBOLS[planetName]?.symbol || '⭐'}
                        </span>
                        <span style={{ color: '#1f2937', fontSize: '0.875rem' }}>{planetName}</span>
                      </div>
                    </td>
                    
                    {/* Sign Column */}
                    <td style={{ 
                      padding: '1rem',
                      borderRight: '1px solid #f3f4f6' 
                    }}>
                      <Tooltip text={`Zodiac sign: ${position.rashi.rashi_name}`}>
                        <div style={{ display: 'flex', alignItems: 'center' }}>
                          <span style={{ 
                            fontSize: '1.25rem',
                            marginRight: '0.75rem' 
                          }}>
                            {RASHI_SYMBOLS[position.rashi.rashi_name]}
                          </span>
                          <span style={{ 
                            fontWeight: '600',
                            color: '#374151',
                            fontSize: '0.875rem'
                          }}>
                            {position.rashi.rashi_name}
                          </span>
                        </div>
                      </Tooltip>
                    </td>
                    
                    {/* Degree Column (0-30 in sign) */}
                    <td style={{ 
                      padding: '1rem', 
                      textAlign: 'center',
                      borderRight: '1px solid #f3f4f6',
                      fontFamily: 'monospace'
                    }}>
                      <div style={{ 
                        fontWeight: '600',
                        color: '#1f2937',
                        fontSize: '0.875rem'
                      }}>
                        {formatDegrees(position.longitude_in_rashi || (position.longitude % 30))}
                      </div>
                      {position.is_retrograde && (
                        <div style={{
                          fontSize: '0.6rem',
                          color: '#dc2626',
                          fontWeight: 'bold',
                          marginTop: '0.125rem'
                        }}>R</div>
                      )}
                    </td>
                    
                    {/* Nakshatra Column */}
                    <td style={{ 
                      padding: '1rem',
                      borderRight: '1px solid #f3f4f6'
                    }}>
                      <Tooltip text={`Nakshatra (lunar mansion): ${position.nakshatra.name}`}>
                        <div style={{ fontSize: '0.875rem' }}>
                          <div style={{ 
                            fontWeight: '600',
                            color: '#374151',
                            marginBottom: '0.125rem'
                          }}>
                            {position.nakshatra.name}
                          </div>
                        </div>
                      </Tooltip>
                    </td>
                    
                    {/* Pada Column */}
                    <td style={{ 
                      padding: '1rem', 
                      textAlign: 'center',
                      borderRight: '1px solid #f3f4f6'
                    }}>
                      <div style={{ 
                        fontSize: '0.875rem',
                        fontWeight: '600',
                        color: '#1f2937',
                        backgroundColor: '#f3f4f6',
                        padding: '0.25rem 0.5rem',
                        borderRadius: '0.25rem',
                        display: 'inline-block'
                      }}>
                        {position.nakshatra.pada}
                      </div>
                    </td>
                    
                    {/* Dignity Column */}
                    <td style={{ padding: '1rem' }}>
                      <Tooltip text={`Dignity: ${position.dignity} - indicates planetary strength in this sign`}>
                        <span style={{
                          padding: '0.375rem 0.75rem',
                          borderRadius: '0.375rem',
                          fontSize: '0.75rem',
                          fontWeight: '600',
                          display: 'inline-block',
                          backgroundColor: 
                            position.dignity === 'Exalted' ? '#dcfce7' :
                            position.dignity === 'Debilitated' ? '#fee2e2' :
                            position.dignity === 'Own Sign' ? '#dbeafe' :
                            position.dignity === 'Moolatrikona' ? '#fef3c7' : '#f3f4f6',
                          color:
                            position.dignity === 'Exalted' ? '#166534' :
                            position.dignity === 'Debilitated' ? '#991b1b' :
                            position.dignity === 'Own Sign' ? '#1e40af' :
                            position.dignity === 'Moolatrikona' ? '#92400e' : '#6b7280',
                          border: '1px solid',
                          borderColor:
                            position.dignity === 'Exalted' ? '#bbf7d0' :
                            position.dignity === 'Debilitated' ? '#fecaca' :
                            position.dignity === 'Own Sign' ? '#bfdbfe' :
                            position.dignity === 'Moolatrikona' ? '#fde68a' : '#e5e7eb'
                        }}>
                          {position.dignity}
                        </span>
                        {position.is_combusted && (
                          <div style={{
                            marginTop: '0.25rem'
                          }}>
                            <Tooltip text="Planet is too close to the Sun and weakened">
                              <span style={{ 
                                color: '#ea580c', 
                                fontSize: '0.75rem',
                                backgroundColor: '#fed7aa',
                                padding: '0.125rem 0.375rem',
                                borderRadius: '0.25rem'
                              }}>🔥 Combusted</span>
                            </Tooltip>
                          </div>
                        )}
                      </Tooltip>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Additional Sections with Better Styling */}
        <div style={{ padding: '2rem', borderBottom: '1px solid #e5e7eb' }}>
          {/* Dasha Timeline */}
          {birthData.planetary_positions.Moon && (
            <DashaTimeline
              moonLongitude={birthData.planetary_positions.Moon.longitude}
              birthDatetime={birthData.birth_data.birth_datetime}
            />
          )}
        </div>

        <div style={{ padding: '2rem', borderBottom: '1px solid #e5e7eb' }}>
          {/* Divisional Charts */}
          <DivisionalCharts planetaryPositions={birthData.planetary_positions} />
        </div>

        {/* Enhanced Footer */}
        <div style={{
          padding: '3rem 2rem',
          background: 'linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)',
          textAlign: 'center'
        }}>
          {/* Success Message */}
          <div style={{
            marginBottom: '2rem',
            padding: '1.5rem',
            backgroundColor: 'white',
            border: '2px solid #10b981',
            borderRadius: '1rem',
            display: 'inline-block',
            boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
          }}>
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>✨</div>
            <div style={{
              color: '#065f46',
              fontSize: '1.125rem',
              fontWeight: '600'
            }}>
              ✅ <strong>Your Chart is Ready!</strong>
            </div>
            <div style={{
              color: '#059669',
              fontSize: '0.875rem',
              marginTop: '0.5rem'
            }}>
              Profile saved and accessible from "Saved Profiles" above
            </div>
          </div>

          {/* Enhanced Action Buttons */}
          <div style={{
            display: 'flex',
            gap: '1rem',
            justifyContent: 'center',
            flexWrap: 'wrap'
          }}>
            <button
              onClick={() => window.scrollTo({ top: 0, behavior: 'smooth' })}
              style={{
                padding: '1rem 2rem',
                backgroundColor: '#3b82f6',
                color: 'white',
                border: 'none',
                borderRadius: '0.75rem',
                fontSize: '0.875rem',
                fontWeight: '600',
                cursor: 'pointer',
                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                transition: 'all 0.2s',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = '#2563eb';
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0, 0, 0, 0.1)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = '#3b82f6';
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0, 0, 0, 0.1)';
              }}
            >
              <span>📝</span> Create Another Chart
            </button>
        
            <button
              onClick={() => window.print()}
              style={{
                padding: '1rem 2rem',
                backgroundColor: '#10b981',
                color: 'white',
                border: 'none',
                borderRadius: '0.75rem',
                fontSize: '0.875rem',
                fontWeight: '600',
                cursor: 'pointer',
                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                transition: 'all 0.2s',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = '#059669';
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0, 0, 0, 0.1)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = '#10b981';
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0, 0, 0, 0.1)';
              }}
            >
              <span>🖨️</span> Print Chart
            </button>

            <button
              onClick={() => setShowTooltips(!showTooltips)}
              style={{
                padding: '1rem 2rem',
                backgroundColor: showTooltips ? '#8b5cf6' : '#6b7280',
                color: 'white',
                border: 'none',
                borderRadius: '0.75rem',
                fontSize: '0.875rem',
                fontWeight: '600',
                cursor: 'pointer',
                boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)',
                transition: 'all 0.2s',
                display: 'flex',
                alignItems: 'center',
                gap: '0.5rem'
              }}
              onMouseEnter={(e) => {
                e.currentTarget.style.backgroundColor = showTooltips ? '#7c3aed' : '#4b5563';
                e.currentTarget.style.transform = 'translateY(-2px)';
                e.currentTarget.style.boxShadow = '0 10px 15px -3px rgba(0, 0, 0, 0.1)';
              }}
              onMouseLeave={(e) => {
                e.currentTarget.style.backgroundColor = showTooltips ? '#8b5cf6' : '#6b7280';
                e.currentTarget.style.transform = 'translateY(0)';
                e.currentTarget.style.boxShadow = '0 4px 6px -1px rgba(0, 0, 0, 0.1)';
              }}
            >
              <span>{showTooltips ? '🔍' : '❓'}</span> 
              {showTooltips ? 'Hide Help' : 'Show Help'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
