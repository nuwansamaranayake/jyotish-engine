/**
 * Dasha Timeline Component
 * 
 * Displays Vimshottari Dasha periods with expandable tree structure.
 * Shows Mahadasha → Antardasha → Pratyantardasha with date ranges.
 */

import { useState, useEffect } from 'react';
import { dashaAPI } from '../services/api';
import { PLANET_SYMBOLS } from '../types/chart.types';

interface DashaTimelineProps {
  moonLongitude: number;
  birthDatetime: string;
}

export default function DashaTimeline({ moonLongitude, birthDatetime }: DashaTimelineProps) {
  const [dashaData, setDashaData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [expandedMaha, setExpandedMaha] = useState<number | null>(0); // Expand first by default
  const [expandedAntar, setExpandedAntar] = useState<{[key: string]: number | null}>({});

  useEffect(() => {
    loadDashas();
  }, [moonLongitude, birthDatetime]);

  const loadDashas = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await dashaAPI.calculate(moonLongitude, birthDatetime, 9);
      setDashaData(data);
    } catch (err: any) {
      console.error('Failed to load dashas:', err);
      setError(err.response?.data?.detail || 'Failed to load dasha data');
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { 
      year: 'numeric', 
      month: 'short', 
      day: 'numeric' 
    });
  };

  const formatDuration = (years: number) => {
    const wholeYears = Math.floor(years);
    const months = Math.floor((years - wholeYears) * 12);
    const days = Math.floor(((years - wholeYears) * 12 - months) * 30);
    
    const parts = [];
    if (wholeYears > 0) parts.push(`${wholeYears}y`);
    if (months > 0) parts.push(`${months}m`);
    if (days > 0) parts.push(`${days}d`);
    
    return parts.join(' ') || '0d';
  };

  const toggleMahadasha = (index: number) => {
    setExpandedMaha(expandedMaha === index ? null : index);
  };

  const toggleAntardasha = (mahaIndex: number, antarIndex: number) => {
    const key = `${mahaIndex}-${antarIndex}`;
    setExpandedAntar({
      ...expandedAntar,
      [key]: expandedAntar[key] === antarIndex ? null : antarIndex,
    });
  };

  const getPlanetColor = (planet: string) => {
    return PLANET_SYMBOLS[planet]?.color || '#6b7280';
  };

  const isCurrentPeriod = (startDate: string, endDate: string) => {
    const now = new Date();
    const start = new Date(startDate);
    const end = new Date(endDate);
    return start <= now && now < end;
  };

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <div style={{ fontSize: '2rem', marginBottom: '1rem' }}>⏳</div>
        <div>Loading Dasha Timeline...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ 
        padding: '1rem', 
        backgroundColor: '#fee2e2', 
        border: '1px solid #fecaca',
        borderRadius: '0.5rem',
        color: '#991b1b'
      }}>
        <strong>❌ Error:</strong> {error}
      </div>
    );
  }

  if (!dashaData || !dashaData.dasha_tree) {
    return null;
  }

  return (
    <div style={{
      backgroundColor: 'white',
      padding: '1.5rem',
      borderRadius: '0.75rem',
      marginBottom: '1.5rem',
      boxShadow: '0 1px 3px rgba(0, 0, 0, 0.1)',
    }}>
      {/* Header */}
      <h3 style={{ 
        fontSize: '1.125rem', 
        fontWeight: '600', 
        marginBottom: '1rem',
        color: '#1f2937',
      }}>
        🕐 Vimshottari Dasha Timeline
      </h3>

      {/* Dasha Info */}
      <div style={{
        padding: '0.75rem',
        backgroundColor: '#f0f9ff',
        borderRadius: '0.5rem',
        marginBottom: '1rem',
        fontSize: '0.875rem',
      }}>
        <div><strong>Moon Nakshatra:</strong> #{dashaData.moon_nakshatra}</div>
        <div><strong>Starting Dasha Lord:</strong> {dashaData.starting_dasha_lord}</div>
        <div><strong>Balance at Birth:</strong> {dashaData.balance_years} years</div>
      </div>

      {/* Dasha Tree */}
      <div style={{ marginTop: '1rem' }}>
        {dashaData.dasha_tree.map((maha: any, mahaIndex: number) => {
          const isMahaExpanded = expandedMaha === mahaIndex;
          const isMahaCurrent = isCurrentPeriod(maha.start_date, maha.end_date);

          return (
            <div key={mahaIndex} style={{ marginBottom: '0.5rem' }}>
              {/* Mahadasha */}
              <div
                onClick={() => toggleMahadasha(mahaIndex)}
                style={{
                  padding: '0.75rem',
                  backgroundColor: isMahaCurrent ? '#dbeafe' : '#f9fafb',
                  border: `2px solid ${isMahaCurrent ? '#3b82f6' : '#e5e7eb'}`,
                  borderRadius: '0.5rem',
                  cursor: 'pointer',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  fontWeight: '600',
                }}
                onMouseEnter={(e) => {
                  if (!isMahaCurrent) e.currentTarget.style.backgroundColor = '#f3f4f6';
                }}
                onMouseLeave={(e) => {
                  if (!isMahaCurrent) e.currentTarget.style.backgroundColor = '#f9fafb';
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                  <span>{isMahaExpanded ? '📂' : '📁'}</span>
                  <span style={{ color: getPlanetColor(maha.planet) }}>
                    {PLANET_SYMBOLS[maha.planet]?.symbol} {maha.planet}
                  </span>
                  {maha.is_balance && (
                    <span style={{ fontSize: '0.75rem', color: '#ef4444' }}>(Balance)</span>
                  )}
                  {isMahaCurrent && (
                    <span style={{ fontSize: '0.75rem', color: '#3b82f6', fontWeight: 'bold' }}>
                      ● CURRENT
                    </span>
                  )}
                </div>
                <div style={{ fontSize: '0.875rem', color: '#6b7280' }}>
                  {formatDate(maha.start_date)} - {formatDate(maha.end_date)}
                  <span style={{ marginLeft: '0.5rem' }}>({formatDuration(maha.duration_years)})</span>
                </div>
              </div>

              {/* Antardashas */}
              {isMahaExpanded && maha.antardashas && (
                <div style={{ marginLeft: '1.5rem', marginTop: '0.5rem' }}>
                  {maha.antardashas.map((antar: any, antarIndex: number) => {
                    const isAntarExpanded = expandedAntar[`${mahaIndex}-${antarIndex}`] === antarIndex;
                    const isAntarCurrent = isCurrentPeriod(antar.start_date, antar.end_date);

                    return (
                      <div key={antarIndex} style={{ marginBottom: '0.25rem' }}>
                        {/* Antardasha */}
                        <div
                          onClick={() => toggleAntardasha(mahaIndex, antarIndex)}
                          style={{
                            padding: '0.5rem',
                            backgroundColor: isAntarCurrent ? '#e0f2fe' : 'white',
                            border: `1px solid ${isAntarCurrent ? '#0ea5e9' : '#d1d5db'}`,
                            borderRadius: '0.375rem',
                            cursor: 'pointer',
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            fontSize: '0.875rem',
                          }}
                          onMouseEnter={(e) => {
                            if (!isAntarCurrent) e.currentTarget.style.backgroundColor = '#f9fafb';
                          }}
                          onMouseLeave={(e) => {
                            if (!isAntarCurrent) e.currentTarget.style.backgroundColor = 'white';
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <span style={{ fontSize: '0.75rem' }}>
                              {isAntarExpanded ? '▼' : '▶'}
                            </span>
                            <span style={{ color: getPlanetColor(antar.planet) }}>
                              {PLANET_SYMBOLS[antar.planet]?.symbol} {antar.planet}
                            </span>
                            {isAntarCurrent && (
                              <span style={{ fontSize: '0.7rem', color: '#0ea5e9' }}>● CURRENT</span>
                            )}
                          </div>
                          <div style={{ fontSize: '0.75rem', color: '#6b7280' }}>
                            {formatDate(antar.start_date)} - {formatDate(antar.end_date)}
                            <span style={{ marginLeft: '0.5rem' }}>({formatDuration(antar.duration_years)})</span>
                          </div>
                        </div>

                        {/* Pratyantardashas */}
                        {isAntarExpanded && antar.pratyantar_dashas && (
                          <div style={{ marginLeft: '1.5rem', marginTop: '0.25rem' }}>
                            {antar.pratyantar_dashas.map((pratyantar: any, pratyIndex: number) => {
                              const isPratyCurrent = isCurrentPeriod(pratyantar.start_date, pratyantar.end_date);
                              
                              return (
                                <div
                                  key={pratyIndex}
                                  style={{
                                    padding: '0.375rem 0.5rem',
                                    backgroundColor: isPratyCurrent ? '#f0f9ff' : '#fafafa',
                                    border: `1px solid ${isPratyCurrent ? '#38bdf8' : '#e5e7eb'}`,
                                    borderRadius: '0.25rem',
                                    marginBottom: '0.125rem',
                                    fontSize: '0.75rem',
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'center',
                                  }}
                                >
                                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.375rem' }}>
                                    <span style={{ color: getPlanetColor(pratyantar.planet) }}>
                                      {PLANET_SYMBOLS[pratyantar.planet]?.symbol} {pratyantar.planet}
                                    </span>
                                    {isPratyCurrent && (
                                      <span style={{ fontSize: '0.65rem', color: '#38bdf8' }}>● NOW</span>
                                    )}
                                  </div>
                                  <div style={{ color: '#9ca3af' }}>
                                    {formatDate(pratyantar.start_date)} - {formatDate(pratyantar.end_date)}
                                    <span style={{ marginLeft: '0.375rem' }}>({pratyantar.duration_days}d)</span>
                                  </div>
                                </div>
                              );
                            })}
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Legend */}
      <div style={{
        marginTop: '1rem',
        padding: '0.75rem',
        backgroundColor: '#f9fafb',
        borderRadius: '0.5rem',
        fontSize: '0.75rem',
        color: '#6b7280',
      }}>
        <strong>Legend:</strong> Click to expand/collapse periods. Current running periods are highlighted in blue.
      </div>
    </div>
  );
}
