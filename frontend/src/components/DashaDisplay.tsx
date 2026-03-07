/**
 * Comprehensive Dasha Display Component
 * 
 * Displays all three Dasha systems (Vimshottari, Yogini, Chara) with modern drill-down interface.
 * Features:
 * - Tab interface for switching between systems
 * - Expandable/collapsible hierarchy
 * - Visual timeline representation
 * - Current period highlighting
 * - Responsive design
 */

import { useState, useEffect } from 'react';
import { ChevronDown, ChevronRight, Calendar, Clock, TrendingUp } from 'lucide-react';
import axios from 'axios';
import { formatDateSafe, isCurrentPeriod } from '../utils/dateUtils';

interface DashaDisplayProps {
  moonLongitude: number;
  ascendantLongitude: number;
  planetaryPositions: any;
  birthDatetime: string;
}

const PLANET_COLORS: { [key: string]: string } = {
  Sun: '#FF6B35',
  Moon: '#6DB1BF',
  Mars: '#DC143C',
  Mercury: '#228B22',
  Jupiter: '#FFD700',
  Venus: '#FF69B4',
  Saturn: '#000080',
  Rahu: '#8B4513',
  Ketu: '#808080',
};

const PLANET_SYMBOLS: { [key: string]: string } = {
  Sun: '☉',
  Moon: '☽',
  Mars: '♂',
  Mercury: '☿',
  Jupiter: '♃',
  Venus: '♀',
  Saturn: '♄',
  Rahu: '☊',
  Ketu: '☋',
};

export default function DashaDisplay({
  moonLongitude,
  ascendantLongitude,
  planetaryPositions,
  birthDatetime,
}: DashaDisplayProps) {
  const [dashaData, setDashaData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedSystem, setSelectedSystem] = useState<'vimshottari' | 'yogini' | 'chara' | 'kaal_chakra'>('vimshottari');
  const [expandedMaha, setExpandedMaha] = useState<number | null>(null);
  const [expandedAntar, setExpandedAntar] = useState<{ [key: string]: number | null }>({});
  const [expandedYogini, setExpandedYogini] = useState<number | null>(null);
  const [expandedChara, setExpandedChara] = useState<number | null>(null);
  const [expandedKCD, setExpandedKCD] = useState<number | null>(null);

  useEffect(() => {
    loadDashas();
  }, [moonLongitude, ascendantLongitude, birthDatetime]);

  const loadDashas = async () => {
    try {
      setLoading(true);
      setError(null);

      // Fetch all three dasha systems
      const API_BASE = import.meta.env.VITE_API_URL
          || (window.location.hostname === 'localhost'
              ? 'http://localhost:8000'
              : `${window.location.origin}/api`);
      const response = await axios.post(`${API_BASE}/api/v1/dashas/comprehensive`, {
        moon_longitude: moonLongitude,
        ascendant_longitude: ascendantLongitude,
        planetary_positions: planetaryPositions,
        birth_datetime: birthDatetime,
        current_date: new Date().toISOString(),
      });

      console.log('Dasha API Response:', response.data);
      console.log('Yogini timeline first item:', response.data.yogini?.timeline?.[0]);
      console.log('Chara timeline first item:', response.data.chara?.timeline?.[0]);
      
      setDashaData(response.data);
      
      // Auto-expand current mahadasha for Vimshottari
      if (response.data.vimshottari?.mahadasha_timeline) {
        const currentIndex = response.data.vimshottari.mahadasha_timeline.findIndex(
          (maha: any) => isCurrentPeriod(maha.start_date, maha.end_date)
        );
        if (currentIndex >= 0) {
          setExpandedMaha(currentIndex);
        }
      }
    } catch (err: any) {
      console.error('Failed to load dashas:', err);
      setError(err.response?.data?.detail || 'Failed to load dasha data');
    } finally {
      setLoading(false);
    }
  };

  // Using imported dateUtils.formatDateSafe to avoid timezone issues
  const formatDate = (dateStr: string) => formatDateSafe(dateStr);

  const formatDuration = (years: number) => {
    const wholeYears = Math.floor(years);
    const months = Math.floor((years - wholeYears) * 12);

    const parts = [];
    if (wholeYears > 0) parts.push(`${wholeYears}y`);
    if (months > 0) parts.push(`${months}m`);

    return parts.join(' ') || '< 1m';
  };

  // Removed - using imported isCurrentPeriod from dateUtils

  const toggleMahadasha = (index: number) => {
    setExpandedMaha(expandedMaha === index ? null : index);
  };

  const toggleAntardasha = (mahaIndex: number, antarIndex: number) => {
    const key = `${mahaIndex}-${antarIndex}`;
    setExpandedAntar({
      ...expandedAntar,
      [key]: expandedAntar[key] !== undefined ? undefined : antarIndex,
    });
  };

  if (loading) {
    return (
      <div style={{
        padding: '3rem 2rem',
        textAlign: 'center',
        backgroundColor: 'white',
        borderRadius: '1rem',
        boxShadow: '0 4px 6px rgba(0, 0, 0, 0.1)',
      }}>
        <div style={{
          width: '4rem',
          height: '4rem',
          border: '4px solid #e5e7eb',
          borderTop: '4px solid #3b82f6',
          borderRadius: '50%',
          animation: 'spin 1s linear infinite',
          margin: '0 auto 1rem',
        }} />
        <div style={{ fontSize: '1.125rem', color: '#374151' }}>
          Loading Dasha Systems...
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{
        padding: '1.5rem',
        backgroundColor: '#fee2e2',
        border: '2px solid #fecaca',
        borderRadius: '0.75rem',
        color: '#991b1b',
      }}>
        <strong>❌ Error:</strong> {error}
        <button
          onClick={loadDashas}
          style={{
            marginTop: '1rem',
            padding: '0.5rem 1rem',
            backgroundColor: '#dc2626',
            color: 'white',
            border: 'none',
            borderRadius: '0.5rem',
            cursor: 'pointer',
            fontWeight: '600',
          }}
        >
          Retry
        </button>
      </div>
    );
  }

  if (!dashaData) return null;

  return (
    <div style={{
      backgroundColor: 'white',
      borderRadius: '1.5rem',
      boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)',
      overflow: 'hidden',
      marginBottom: '2rem',
    }}>
      {/* Header */}
      <div style={{
        background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        padding: '2rem',
        color: 'white',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '1rem' }}>
          <Calendar size={32} />
          <div>
            <h2 style={{
              fontSize: '2rem',
              fontWeight: 'bold',
              margin: 0,
            }}>
              Dasha Periods
            </h2>
            <p style={{
              fontSize: '0.875rem',
              opacity: 0.9,
              margin: '0.25rem 0 0 0',
            }}>
              Planetary time periods revealing life phases and events
            </p>
          </div>
        </div>

        {/* System Tabs */}
        <div style={{
          display: 'flex',
          gap: '0.5rem',
          marginTop: '1.5rem',
          flexWrap: 'wrap',
        }}>
          <button
            onClick={() => setSelectedSystem('vimshottari')}
            style={{
              padding: '0.75rem 1.5rem',
              backgroundColor: selectedSystem === 'vimshottari' ? 'rgba(255, 255, 255, 0.25)' : 'rgba(255, 255, 255, 0.1)',
              color: 'white',
              border: `2px solid ${selectedSystem === 'vimshottari' ? 'white' : 'rgba(255, 255, 255, 0.3)'}`,
              borderRadius: '0.75rem',
              fontSize: '0.875rem',
              fontWeight: '600',
              cursor: 'pointer',
              transition: 'all 0.2s',
            }}
          >
            📅 Vimshottari (120yr)
          </button>
          <button
            onClick={() => setSelectedSystem('yogini')}
            style={{
              padding: '0.75rem 1.5rem',
              backgroundColor: selectedSystem === 'yogini' ? 'rgba(255, 255, 255, 0.25)' : 'rgba(255, 255, 255, 0.1)',
              color: 'white',
              border: `2px solid ${selectedSystem === 'yogini' ? 'white' : 'rgba(255, 255, 255, 0.3)'}`,
              borderRadius: '0.75rem',
              fontSize: '0.875rem',
              fontWeight: '600',
              cursor: 'pointer',
              transition: 'all 0.2s',
            }}
          >
            🧘 Yogini (36yr)
          </button>
          <button
            onClick={() => setSelectedSystem('chara')}
            style={{
              padding: '0.75rem 1.5rem',
              backgroundColor: selectedSystem === 'chara' ? 'rgba(255, 255, 255, 0.25)' : 'rgba(255, 255, 255, 0.1)',
              color: 'white',
              border: `2px solid ${selectedSystem === 'chara' ? 'white' : 'rgba(255, 255, 255, 0.3)'}`,
              borderRadius: '0.75rem',
              fontSize: '0.875rem',
              fontWeight: '600',
              cursor: 'pointer',
              transition: 'all 0.2s',
            }}
          >
            ♈ Chara/Jaimini
          </button>
          {dashaData?.kaal_chakra && (
            <button
              onClick={() => setSelectedSystem('kaal_chakra')}
              style={{
                padding: '0.75rem 1.5rem',
                backgroundColor: selectedSystem === 'kaal_chakra' ? 'rgba(255, 255, 255, 0.25)' : 'rgba(255, 255, 255, 0.1)',
                color: 'white',
                border: `2px solid ${selectedSystem === 'kaal_chakra' ? 'white' : 'rgba(255, 255, 255, 0.3)'}`,
                borderRadius: '0.75rem',
                fontSize: '0.875rem',
                fontWeight: '600',
                cursor: 'pointer',
                transition: 'all 0.2s',
              }}
            >
              🔄 Kaal Chakra (100yr)
            </button>
          )}
        </div>
      </div>

      {/* Content */}
      <div style={{ padding: '2rem' }}>
        {/* Vimshottari Dasha */}
        {selectedSystem === 'vimshottari' && dashaData.vimshottari && (
          <VimshottariDisplay
            data={dashaData.vimshottari}
            expandedMaha={expandedMaha}
            expandedAntar={expandedAntar}
            toggleMahadasha={toggleMahadasha}
            toggleAntardasha={toggleAntardasha}
            isCurrentPeriod={isCurrentPeriod}
            formatDate={formatDate}
            formatDuration={formatDuration}
          />
        )}

        {/* Yogini Dasha */}
        {selectedSystem === 'yogini' && dashaData.yogini && (
          <YoginiDisplay
            data={dashaData.yogini}
            expandedYogini={expandedYogini}
            setExpandedYogini={setExpandedYogini}
            isCurrentPeriod={isCurrentPeriod}
            formatDate={formatDate}
            formatDuration={formatDuration}
          />
        )}

        {/* Chara Dasha */}
        {selectedSystem === 'chara' && dashaData.chara && (
          <CharaDisplay
            data={dashaData.chara}
            expandedChara={expandedChara}
            setExpandedChara={setExpandedChara}
            isCurrentPeriod={isCurrentPeriod}
            formatDate={formatDate}
            formatDuration={formatDuration}
          />
        )}

        {/* Kaal Chakra Dasha */}
        {selectedSystem === 'kaal_chakra' && dashaData.kaal_chakra && (
          <KaalChakraDisplay
            data={dashaData.kaal_chakra}
            expandedKCD={expandedKCD}
            setExpandedKCD={setExpandedKCD}
            isCurrentPeriod={isCurrentPeriod}
            formatDate={formatDate}
            formatDuration={formatDuration}
          />
        )}
      </div>
    </div>
  );
}

// Vimshottari Component
function VimshottariDisplay({ data, expandedMaha, expandedAntar, toggleMahadasha, toggleAntardasha, isCurrentPeriod, formatDate, formatDuration }: any) {
  return (
    <div>
      {/* Info Box */}
      <div style={{
        padding: '1rem',
        backgroundColor: '#f0f9ff',
        borderRadius: '0.75rem',
        marginBottom: '2rem',
        border: '1px solid #bfdbfe',
      }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#6b7280', marginBottom: '0.25rem' }}>Moon Nakshatra</div>
            <div style={{ fontWeight: '600', color: '#1e40af' }}>#{data.moon_nakshatra}</div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#6b7280', marginBottom: '0.25rem' }}>Starting Dasha</div>
            <div style={{ fontWeight: '600', color: '#1e40af' }}>{data.starting_dasha_lord}</div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#6b7280', marginBottom: '0.25rem' }}>Balance at Birth</div>
            <div style={{ fontWeight: '600', color: '#1e40af' }}>{data.balance_years.toFixed(2)} years</div>
          </div>
        </div>
      </div>

      {/* Current Period Highlight */}
      <div style={{
        background: 'linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%)',
        padding: '1.5rem',
        borderRadius: '1rem',
        marginBottom: '2rem',
        border: '2px solid #3b82f6',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
          <Clock size={20} style={{ color: '#1e40af' }} />
          <div style={{ fontWeight: '600', color: '#1e40af' }}>Currently Running</div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem' }}>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#64748b', marginBottom: '0.25rem' }}>Mahadasha</div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <span style={{ fontSize: '1.5rem' }}>{PLANET_SYMBOLS[data.current.mahadasha.planet]}</span>
              <span style={{ fontSize: '1.125rem', fontWeight: 'bold', color: PLANET_COLORS[data.current.mahadasha.planet] }}>
                {data.current.mahadasha.planet}
              </span>
            </div>
            <div style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '0.25rem' }}>
              {formatDate(data.current.mahadasha.start_date)} - {formatDate(data.current.mahadasha.end_date)}
            </div>
          </div>
          {data.current.antardasha && (
            <div>
              <div style={{ fontSize: '0.75rem', color: '#64748b', marginBottom: '0.25rem' }}>Antardasha</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ fontSize: '1.25rem' }}>{PLANET_SYMBOLS[data.current.antardasha.planet]}</span>
                <span style={{ fontSize: '1rem', fontWeight: '600', color: PLANET_COLORS[data.current.antardasha.planet] }}>
                  {data.current.antardasha.planet}
                </span>
              </div>
              <div style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '0.25rem' }}>
                {formatDate(data.current.antardasha.start_date)} - {formatDate(data.current.antardasha.end_date)}
              </div>
            </div>
          )}
          {data.current.pratyantardasha && (
            <div>
              <div style={{ fontSize: '0.75rem', color: '#64748b', marginBottom: '0.25rem' }}>Pratyantardasha</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ fontSize: '1rem' }}>{PLANET_SYMBOLS[data.current.pratyantardasha.planet]}</span>
                <span style={{ fontSize: '0.875rem', fontWeight: '600', color: PLANET_COLORS[data.current.pratyantardasha.planet] }}>
                  {data.current.pratyantardasha.planet}
                </span>
              </div>
              <div style={{ fontSize: '0.75rem', color: '#64748b', marginTop: '0.25rem' }}>
                {formatDate(data.current.pratyantardasha.start_date)} - {formatDate(data.current.pratyantardasha.end_date)}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Timeline */}
      <div style={{ marginTop: '2rem' }}>
        <h3 style={{ fontSize: '1.125rem', fontWeight: '600', marginBottom: '1rem', color: '#1f2937' }}>
          Complete Mahadasha Timeline
        </h3>

        {data.mahadasha_timeline.map((maha: any, mahaIndex: number) => {
          const isMahaExpanded = expandedMaha === mahaIndex;
          const isMahaCurrent = isCurrentPeriod(maha.start_date, maha.end_date);

          return (
            <div key={mahaIndex} style={{ marginBottom: '0.75rem' }}>
              {/* Mahadasha */}
              <div
                onClick={() => toggleMahadasha(mahaIndex)}
                style={{
                  padding: '1rem',
                  backgroundColor: isMahaCurrent ? '#dbeafe' : '#f9fafb',
                  border: `2px solid ${isMahaCurrent ? '#3b82f6' : '#e5e7eb'}`,
                  borderRadius: '0.75rem',
                  cursor: 'pointer',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  transition: 'all 0.2s',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.transform = 'translateX(4px)';
                  e.currentTarget.style.boxShadow = '0 4px 6px rgba(0, 0, 0, 0.1)';
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.transform = 'translateX(0)';
                  e.currentTarget.style.boxShadow = 'none';
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  {isMahaExpanded ? <ChevronDown size={20} /> : <ChevronRight size={20} />}
                  <span style={{ fontSize: '1.5rem' }}>{PLANET_SYMBOLS[maha.planet]}</span>
                  <div>
                    <div style={{
                      fontWeight: '600',
                      fontSize: '1rem',
                      color: PLANET_COLORS[maha.planet],
                    }}>
                      {maha.planet}
                      {maha.is_balance && (
                        <span style={{ fontSize: '0.75rem', marginLeft: '0.5rem', color: '#ef4444' }}>(Balance)</span>
                      )}
                      {isMahaCurrent && (
                        <span style={{ fontSize: '0.75rem', marginLeft: '0.5rem', color: '#3b82f6', fontWeight: 'bold' }}>
                          ● CURRENT
                        </span>
                      )}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: '#6b7280' }}>
                      {formatDuration(maha.duration_years)}
                    </div>
                  </div>
                </div>
                <div style={{ textAlign: 'right', fontSize: '0.875rem', color: '#6b7280' }}>
                  <div>{formatDate(maha.start_date)}</div>
                  <div>{formatDate(maha.end_date)}</div>
                </div>
              </div>

              {/* Antardashas (if expanded and available) */}
              {isMahaExpanded && maha.antardashas && (
                <div style={{ marginLeft: '2rem', marginTop: '0.5rem' }}>
                  {maha.antardashas.map((antar: any, antarIndex: number) => {
                    const isAntarExpanded = expandedAntar[`${mahaIndex}-${antarIndex}`] !== undefined;
                    const isAntarCurrent = isCurrentPeriod(antar.start_date, antar.end_date);

                    return (
                      <div key={antarIndex} style={{ marginBottom: '0.5rem' }}>
                        {/* Antardasha */}
                        <div
                          onClick={() => toggleAntardasha(mahaIndex, antarIndex)}
                          style={{
                            padding: '0.75rem',
                            backgroundColor: isAntarCurrent ? '#e0f2fe' : 'white',
                            border: `1px solid ${isAntarCurrent ? '#0ea5e9' : '#d1d5db'}`,
                            borderRadius: '0.5rem',
                            cursor: 'pointer',
                            display: 'flex',
                            justifyContent: 'space-between',
                            alignItems: 'center',
                            fontSize: '0.875rem',
                            transition: 'all 0.2s',
                          }}
                          onMouseEnter={(e) => {
                            e.currentTarget.style.backgroundColor = isAntarCurrent ? '#e0f2fe' : '#f9fafb';
                          }}
                          onMouseLeave={(e) => {
                            e.currentTarget.style.backgroundColor = isAntarCurrent ? '#e0f2fe' : 'white';
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                            <span style={{ fontSize: '0.75rem' }}>
                              {isAntarExpanded ? '▼' : '▶'}
                            </span>
                            <span style={{ fontSize: '1.25rem' }}>{PLANET_SYMBOLS[antar.planet]}</span>
                            <span style={{ fontWeight: '600', color: PLANET_COLORS[antar.planet] }}>
                              {antar.planet}
                            </span>
                            {isAntarCurrent && (
                              <span style={{ fontSize: '0.7rem', color: '#0ea5e9', fontWeight: 'bold' }}>● CURRENT</span>
                            )}
                          </div>
                          <div style={{ textAlign: 'right', fontSize: '0.75rem', color: '#6b7280' }}>
                            <div>{formatDate(antar.start_date)} - {formatDate(antar.end_date)}</div>
                            <div>({formatDuration(antar.duration_years)})</div>
                          </div>
                        </div>

                        {/* Pratyantardashas (if expanded) */}
                        {isAntarExpanded && antar.pratyantar_dashas && (
                          <div style={{ marginLeft: '1.5rem', marginTop: '0.5rem' }}>
                            {antar.pratyantar_dashas.map((pratyantar: any, pratyIndex: number) => {
                              const isPratyCurrent = isCurrentPeriod(pratyantar.start_date, pratyantar.end_date);

                              return (
                                <div
                                  key={pratyIndex}
                                  style={{
                                    padding: '0.5rem',
                                    backgroundColor: isPratyCurrent ? '#f0f9ff' : '#fafafa',
                                    border: `1px solid ${isPratyCurrent ? '#38bdf8' : '#e5e7eb'}`,
                                    borderRadius: '0.375rem',
                                    marginBottom: '0.25rem',
                                    fontSize: '0.75rem',
                                    display: 'flex',
                                    justifyContent: 'space-between',
                                    alignItems: 'center',
                                  }}
                                >
                                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                                    <span>{PLANET_SYMBOLS[pratyantar.planet]}</span>
                                    <span style={{ fontWeight: '600', color: PLANET_COLORS[pratyantar.planet] }}>
                                      {pratyantar.planet}
                                    </span>
                                    {isPratyCurrent && (
                                      <span style={{ fontSize: '0.65rem', color: '#38bdf8', fontWeight: 'bold' }}>● NOW</span>
                                    )}
                                  </div>
                                  <div style={{ color: '#9ca3af', textAlign: 'right' }}>
                                    <div>{formatDate(pratyantar.start_date)} - {formatDate(pratyantar.end_date)}</div>
                                    <div>({pratyantar.duration_days}d)</div>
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
    </div>
  );
}

// Yogini Display Component
function YoginiDisplay({ data, expandedYogini, setExpandedYogini, isCurrentPeriod, formatDate, formatDuration }: any) {
  const toggleYogini = (index: number) => {
    setExpandedYogini(expandedYogini === index ? null : index);
  };

  return (
    <div>
      {/* Info Box */}
      <div style={{
        padding: '1rem',
        backgroundColor: '#fef3c7',
        borderRadius: '0.75rem',
        marginBottom: '2rem',
        border: '1px solid #fde68a',
      }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#92400e', marginBottom: '0.25rem' }}>Moon Nakshatra</div>
            <div style={{ fontWeight: '600', color: '#78350f' }}>#{data.moon_nakshatra}</div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#92400e', marginBottom: '0.25rem' }}>Starting Yogini</div>
            <div style={{ fontWeight: '600', color: '#78350f' }}>{data.starting_yogini} ({data.starting_planet})</div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#92400e', marginBottom: '0.25rem' }}>Balance at Birth</div>
            <div style={{ fontWeight: '600', color: '#78350f' }}>{data.balance_years.toFixed(2)} years</div>
          </div>
        </div>
      </div>

      {/* Current Period */}
      <div style={{
        background: 'linear-gradient(135deg, #fef3c7 0%, #fde68a 100%)',
        padding: '1.5rem',
        borderRadius: '1rem',
        marginBottom: '2rem',
        border: '2px solid #f59e0b',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
          <Clock size={20} style={{ color: '#92400e' }} />
          <div style={{ fontWeight: '600', color: '#92400e' }}>Currently Running</div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem' }}>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#92400e', marginBottom: '0.25rem' }}>Main Dasha</div>
            <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#78350f', marginBottom: '0.25rem' }}>
              {data.current.main_dasha.yogini} Yogini
            </div>
            <div style={{ fontSize: '0.875rem', color: '#92400e' }}>
              {PLANET_SYMBOLS[data.current.main_dasha.planet]} {data.current.main_dasha.planet}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#92400e', marginTop: '0.25rem' }}>
              {formatDate(data.current.main_dasha.start_date)} - {formatDate(data.current.main_dasha.end_date)}
            </div>
          </div>
          {data.current.sub_period && (
            <div>
              <div style={{ fontSize: '0.75rem', color: '#92400e', marginBottom: '0.25rem' }}>Sub-period</div>
              <div style={{ fontSize: '1.125rem', fontWeight: '600', color: '#78350f', marginBottom: '0.25rem' }}>
                {data.current.sub_period.yogini}
              </div>
              <div style={{ fontSize: '0.875rem', color: '#92400e' }}>
                {PLANET_SYMBOLS[data.current.sub_period.planet]} {data.current.sub_period.planet}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#92400e', marginTop: '0.25rem' }}>
                {formatDate(data.current.sub_period.start_date)} - {formatDate(data.current.sub_period.end_date)}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Timeline with Drill-down */}
      <div style={{ marginTop: '2rem' }}>
        <h3 style={{ fontSize: '1.125rem', fontWeight: '600', marginBottom: '1rem', color: '#1f2937' }}>
          Complete Yogini Dasha Timeline
        </h3>

        {data.timeline.map((yogini: any, yoginiIndex: number) => {
          const isYoginiExpanded = expandedYogini === yoginiIndex;
          const isYoginiCurrent = isCurrentPeriod(yogini.start_date, yogini.end_date);
          
          // Debug logging
          if (yoginiIndex === 0) {
            console.log('Yogini item:', yogini);
            console.log('Has sub_periods:', !!yogini.sub_periods);
            console.log('Is expanded:', isYoginiExpanded);
          }

          return (
            <div key={yoginiIndex} style={{ marginBottom: '0.75rem' }}>
              {/* Main Yogini Dasha */}
              <div
                onClick={() => toggleYogini(yoginiIndex)}
                style={{
                  padding: '1rem',
                  backgroundColor: isYoginiCurrent ? '#fef3c7' : '#f9fafb',
                  border: `2px solid ${isYoginiCurrent ? '#f59e0b' : '#e5e7eb'}`,
                  borderRadius: '0.75rem',
                  cursor: 'pointer',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  transition: 'all 0.2s',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.transform = 'translateX(4px)';
                  e.currentTarget.style.boxShadow = '0 4px 6px rgba(0, 0, 0, 0.1)';
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.transform = 'translateX(0)';
                  e.currentTarget.style.boxShadow = 'none';
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  {isYoginiExpanded ? <ChevronDown size={20} /> : <ChevronRight size={20} />}
                  <span style={{ fontSize: '1.5rem' }}>{PLANET_SYMBOLS[yogini.planet]}</span>
                  <div>
                    <div style={{
                      fontWeight: '600',
                      fontSize: '1rem',
                      color: PLANET_COLORS[yogini.planet],
                    }}>
                      {yogini.yogini} ({yogini.planet})
                      {yogini.is_balance && (
                        <span style={{ fontSize: '0.75rem', marginLeft: '0.5rem', color: '#ef4444' }}>(Balance)</span>
                      )}
                      {isYoginiCurrent && (
                        <span style={{ fontSize: '0.75rem', marginLeft: '0.5rem', color: '#f59e0b', fontWeight: 'bold' }}>
                          ● CURRENT
                        </span>
                      )}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: '#6b7280' }}>
                      {formatDuration(yogini.duration_years)}
                    </div>
                  </div>
                </div>
                <div style={{ textAlign: 'right', fontSize: '0.875rem', color: '#6b7280' }}>
                  <div>{formatDate(yogini.start_date)}</div>
                  <div>{formatDate(yogini.end_date)}</div>
                </div>
              </div>

              {/* Sub-periods (if expanded and available) */}
              {isYoginiExpanded && yogini.sub_periods && (
                console.log(`Rendering ${yogini.sub_periods.length} sub-periods for Yogini index ${yoginiIndex}`),
                <div style={{ marginLeft: '2rem', marginTop: '0.5rem' }}>
                  {yogini.sub_periods.map((subPeriod: any, subIndex: number) => {
                    const isSubCurrent = isCurrentPeriod(subPeriod.start_date, subPeriod.end_date);

                    return (
                      <div
                        key={subIndex}
                        style={{
                          padding: '0.75rem',
                          backgroundColor: isSubCurrent ? '#fef9e7' : 'white',
                          border: `1px solid ${isSubCurrent ? '#fbbf24' : '#d1d5db'}`,
                          borderRadius: '0.5rem',
                          marginBottom: '0.5rem',
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          fontSize: '0.875rem',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                          <span style={{ fontSize: '1.25rem' }}>{PLANET_SYMBOLS[subPeriod.planet]}</span>
                          <span style={{ fontWeight: '600', color: PLANET_COLORS[subPeriod.planet] }}>
                            {subPeriod.yogini} ({subPeriod.planet})
                          </span>
                          {isSubCurrent && (
                            <span style={{ fontSize: '0.7rem', color: '#fbbf24', fontWeight: 'bold' }}>● CURRENT</span>
                          )}
                        </div>
                        <div style={{ textAlign: 'right', fontSize: '0.75rem', color: '#6b7280' }}>
                          <div>{formatDate(subPeriod.start_date)} - {formatDate(subPeriod.end_date)}</div>
                          <div>({formatDuration(subPeriod.duration_years)} • {subPeriod.duration_days}d)</div>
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
    </div>
  );
}

// Chara Display Component
function CharaDisplay({ data, expandedChara, setExpandedChara, isCurrentPeriod, formatDate, formatDuration }: any) {
  const toggleChara = (index: number) => {
    setExpandedChara(expandedChara === index ? null : index);
  };

  // Zodiac sign symbols
  const SIGN_SYMBOLS: { [key: string]: string } = {
    'Aries': '♈',
    'Taurus': '♉',
    'Gemini': '♊',
    'Cancer': '♋',
    'Leo': '♌',
    'Virgo': '♍',
    'Libra': '♎',
    'Scorpio': '♏',
    'Sagittarius': '♐',
    'Capricorn': '♑',
    'Aquarius': '♒',
    'Pisces': '♓'
  };

  return (
    <div>
      {/* Info Box */}
      <div style={{
        padding: '1rem',
        backgroundColor: '#f0fdf4',
        borderRadius: '0.75rem',
        marginBottom: '2rem',
        border: '1px solid #bbf7d0',
      }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#166534', marginBottom: '0.25rem' }}>Starting Sign</div>
            <div style={{ fontWeight: '600', color: '#14532d' }}>{data.starting_sign}</div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#166534', marginBottom: '0.25rem' }}>Direction</div>
            <div style={{ fontWeight: '600', color: '#14532d' }}>{data.direction}</div>
          </div>
        </div>
      </div>

      {/* Current Period */}
      <div style={{
        background: 'linear-gradient(135deg, #dcfce7 0%, #bbf7d0 100%)',
        padding: '1.5rem',
        borderRadius: '1rem',
        marginBottom: '2rem',
        border: '2px solid #22c55e',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
          <Clock size={20} style={{ color: '#166534' }} />
          <div style={{ fontWeight: '600', color: '#166534' }}>Currently Running</div>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem' }}>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#166534', marginBottom: '0.25rem' }}>Main Dasha</div>
            <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#14532d', marginBottom: '0.25rem' }}>
              {SIGN_SYMBOLS[data.current.main_dasha.sign]} {data.current.main_dasha.sign}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#166534', marginTop: '0.25rem' }}>
              {formatDate(data.current.main_dasha.start_date)} - {formatDate(data.current.main_dasha.end_date)}
            </div>
            <div style={{ fontSize: '0.75rem', color: '#166534' }}>
              ({data.current.main_dasha.duration_years} years)
            </div>
          </div>
          {data.current.sub_dasha && (
            <div>
              <div style={{ fontSize: '0.75rem', color: '#166534', marginBottom: '0.25rem' }}>Sub-dasha</div>
              <div style={{ fontSize: '1.125rem', fontWeight: '600', color: '#14532d', marginBottom: '0.25rem' }}>
                {SIGN_SYMBOLS[data.current.sub_dasha.sign]} {data.current.sub_dasha.sign}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#166534', marginTop: '0.25rem' }}>
                {formatDate(data.current.sub_dasha.start_date)} - {formatDate(data.current.sub_dasha.end_date)}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#166534' }}>
                ({data.current.sub_dasha.duration_days} days)
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Timeline with Drill-down */}
      <div style={{ marginTop: '2rem' }}>
        <h3 style={{ fontSize: '1.125rem', fontWeight: '600', marginBottom: '1rem', color: '#1f2937' }}>
          Complete Chara Dasha Timeline
        </h3>

        {data.timeline.map((sign: any, signIndex: number) => {
          const isCharaExpanded = expandedChara === signIndex;
          const isCharaCurrent = isCurrentPeriod(sign.start_date, sign.end_date);

          return (
            <div key={signIndex} style={{ marginBottom: '0.75rem' }}>
              {/* Main Sign Dasha */}
              <div
                onClick={() => toggleChara(signIndex)}
                style={{
                  padding: '1rem',
                  backgroundColor: isCharaCurrent ? '#dcfce7' : '#f9fafb',
                  border: `2px solid ${isCharaCurrent ? '#22c55e' : '#e5e7eb'}`,
                  borderRadius: '0.75rem',
                  cursor: 'pointer',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  transition: 'all 0.2s',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.transform = 'translateX(4px)';
                  e.currentTarget.style.boxShadow = '0 4px 6px rgba(0, 0, 0, 0.1)';
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.transform = 'translateX(0)';
                  e.currentTarget.style.boxShadow = 'none';
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  {isCharaExpanded ? <ChevronDown size={20} /> : <ChevronRight size={20} />}
                  <span style={{ fontSize: '1.5rem' }}>{SIGN_SYMBOLS[sign.sign]}</span>
                  <div>
                    <div style={{
                      fontWeight: '600',
                      fontSize: '1rem',
                      color: '#1f2937',
                    }}>
                      {sign.sign}
                      {isCharaCurrent && (
                        <span style={{ fontSize: '0.75rem', marginLeft: '0.5rem', color: '#22c55e', fontWeight: 'bold' }}>
                          ● CURRENT
                        </span>
                      )}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: '#6b7280' }}>
                      {sign.duration_years} years • Cycle {sign.cycle}
                    </div>
                  </div>
                </div>
                <div style={{ textAlign: 'right', fontSize: '0.875rem', color: '#6b7280' }}>
                  <div>{formatDate(sign.start_date)}</div>
                  <div>{formatDate(sign.end_date)}</div>
                </div>
              </div>

              {/* Sub-dashas (if expanded and available) */}
              {isCharaExpanded && sign.sub_dashas && (
                <div style={{ marginLeft: '2rem', marginTop: '0.5rem' }}>
                  {sign.sub_dashas.map((subDasha: any, subIndex: number) => {
                    const isSubCurrent = isCurrentPeriod(subDasha.start_date, subDasha.end_date);

                    return (
                      <div
                        key={subIndex}
                        style={{
                          padding: '0.75rem',
                          backgroundColor: isSubCurrent ? '#f0fdf4' : 'white',
                          border: `1px solid ${isSubCurrent ? '#86efac' : '#d1d5db'}`,
                          borderRadius: '0.5rem',
                          marginBottom: '0.5rem',
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          fontSize: '0.875rem',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                          <span style={{ fontSize: '1.25rem' }}>{SIGN_SYMBOLS[subDasha.sign]}</span>
                          <span style={{ fontWeight: '600', color: '#1f2937' }}>
                            {subDasha.sign}
                          </span>
                          {isSubCurrent && (
                            <span style={{ fontSize: '0.7rem', color: '#22c55e', fontWeight: 'bold' }}>● CURRENT</span>
                          )}
                        </div>
                        <div style={{ textAlign: 'right', fontSize: '0.75rem', color: '#6b7280' }}>
                          <div>{formatDate(subDasha.start_date)} - {formatDate(subDasha.end_date)}</div>
                          <div>({subDasha.duration_days} days)</div>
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
    </div>
  );
}

// Kaal Chakra Dasha Display Component
function KaalChakraDisplay({ data, expandedKCD, setExpandedKCD, isCurrentPeriod, formatDate, formatDuration }: any) {
  const toggleKCD = (index: number) => {
    setExpandedKCD(expandedKCD === index ? null : index);
  };

  const SIGN_SYMBOLS: { [key: string]: string } = {
    'Aries': '♈', 'Taurus': '♉', 'Gemini': '♊', 'Cancer': '♋',
    'Leo': '♌', 'Virgo': '♍', 'Libra': '♎', 'Scorpio': '♏',
    'Sagittarius': '♐', 'Capricorn': '♑', 'Aquarius': '♒', 'Pisces': '♓'
  };

  return (
    <div>
      {/* Info Box */}
      <div style={{
        padding: '1rem',
        backgroundColor: '#ede9fe',
        borderRadius: '0.75rem',
        marginBottom: '1.5rem',
        border: '1px solid #c4b5fd',
      }}>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem' }}>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#5b21b6', marginBottom: '0.25rem' }}>Chakra Group</div>
            <div style={{ fontWeight: '600', color: '#4c1d95', textTransform: 'capitalize' }}>{data.chakra_group}</div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#5b21b6', marginBottom: '0.25rem' }}>Direction</div>
            <div style={{ fontWeight: '600', color: '#4c1d95' }}>{data.group}</div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#5b21b6', marginBottom: '0.25rem' }}>Moon Nakshatra / Pada</div>
            <div style={{ fontWeight: '600', color: '#4c1d95' }}>#{data.moon_nakshatra} / Pada {data.moon_pada}</div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#5b21b6', marginBottom: '0.25rem' }}>Starting Sign</div>
            <div style={{ fontWeight: '600', color: '#4c1d95' }}>{SIGN_SYMBOLS[data.starting_sign]} {data.starting_sign}</div>
          </div>
          <div>
            <div style={{ fontSize: '0.75rem', color: '#5b21b6', marginBottom: '0.25rem' }}>Balance at Birth</div>
            <div style={{ fontWeight: '600', color: '#4c1d95' }}>{data.balance_years.toFixed(2)} years</div>
          </div>
        </div>
      </div>

      {/* Deha & Jeeva Highlight */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: '1rem',
        marginBottom: '1.5rem',
      }}>
        <div style={{
          padding: '1.25rem',
          background: 'linear-gradient(135deg, #fef2f2 0%, #fecaca 100%)',
          borderRadius: '1rem',
          border: '2px solid #f87171',
          textAlign: 'center',
        }}>
          <div style={{ fontSize: '0.75rem', color: '#991b1b', marginBottom: '0.5rem', fontWeight: '600', letterSpacing: '0.05em', textTransform: 'uppercase' }}>
            Deha (Body)
          </div>
          <div style={{ fontSize: '2rem', marginBottom: '0.25rem' }}>{SIGN_SYMBOLS[data.deha_sign]}</div>
          <div style={{ fontSize: '1.25rem', fontWeight: 'bold', color: '#991b1b' }}>{data.deha_sign}</div>
        </div>
        <div style={{
          padding: '1.25rem',
          background: 'linear-gradient(135deg, #eff6ff 0%, #bfdbfe 100%)',
          borderRadius: '1rem',
          border: '2px solid #60a5fa',
          textAlign: 'center',
        }}>
          <div style={{ fontSize: '0.75rem', color: '#1e40af', marginBottom: '0.5rem', fontWeight: '600', letterSpacing: '0.05em', textTransform: 'uppercase' }}>
            Jeeva (Soul)
          </div>
          <div style={{ fontSize: '2rem', marginBottom: '0.25rem' }}>{SIGN_SYMBOLS[data.jeeva_sign]}</div>
          <div style={{ fontSize: '1.25rem', fontWeight: 'bold', color: '#1e40af' }}>{data.jeeva_sign}</div>
        </div>
      </div>

      {/* Current Period */}
      {data.current && data.current.main_dasha && (
        <div style={{
          background: 'linear-gradient(135deg, #ede9fe 0%, #c4b5fd 100%)',
          padding: '1.5rem',
          borderRadius: '1rem',
          marginBottom: '2rem',
          border: '2px solid #7c3aed',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
            <Clock size={20} style={{ color: '#5b21b6' }} />
            <div style={{ fontWeight: '600', color: '#5b21b6' }}>Currently Running</div>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: '1rem' }}>
            <div>
              <div style={{ fontSize: '0.75rem', color: '#5b21b6', marginBottom: '0.25rem' }}>Main Dasha</div>
              <div style={{ fontSize: '1.5rem', fontWeight: 'bold', color: '#4c1d95', marginBottom: '0.25rem' }}>
                {SIGN_SYMBOLS[data.current.main_dasha.sign]} {data.current.main_dasha.sign}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#5b21b6', marginTop: '0.25rem' }}>
                {formatDate(data.current.main_dasha.start_date)} - {formatDate(data.current.main_dasha.end_date)}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#5b21b6' }}>
                ({formatDuration(data.current.main_dasha.duration_years)})
              </div>
              <div style={{ display: 'flex', gap: '0.5rem', marginTop: '0.5rem' }}>
                {data.current.main_dasha.is_deha && (
                  <span style={{ fontSize: '0.7rem', padding: '0.15rem 0.5rem', backgroundColor: '#fca5a5', color: '#991b1b', borderRadius: '9999px', fontWeight: '600' }}>DEHA</span>
                )}
                {data.current.main_dasha.is_jeeva && (
                  <span style={{ fontSize: '0.7rem', padding: '0.15rem 0.5rem', backgroundColor: '#93c5fd', color: '#1e40af', borderRadius: '9999px', fontWeight: '600' }}>JEEVA</span>
                )}
              </div>
            </div>
            {data.current.sub_dasha && (
              <div>
                <div style={{ fontSize: '0.75rem', color: '#5b21b6', marginBottom: '0.25rem' }}>Sub-dasha</div>
                <div style={{ fontSize: '1.125rem', fontWeight: '600', color: '#4c1d95', marginBottom: '0.25rem' }}>
                  {SIGN_SYMBOLS[data.current.sub_dasha.sign]} {data.current.sub_dasha.sign}
                </div>
                <div style={{ fontSize: '0.75rem', color: '#5b21b6', marginTop: '0.25rem' }}>
                  {formatDate(data.current.sub_dasha.start_date)} - {formatDate(data.current.sub_dasha.end_date)}
                </div>
                <div style={{ fontSize: '0.75rem', color: '#5b21b6' }}>
                  ({data.current.sub_dasha.duration_days} days)
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Timeline with Drill-down */}
      <div style={{ marginTop: '2rem' }}>
        <h3 style={{ fontSize: '1.125rem', fontWeight: '600', marginBottom: '1rem', color: '#1f2937' }}>
          Complete Kaal Chakra Dasha Timeline
        </h3>

        {data.timeline.map((sign: any, signIndex: number) => {
          const isKCDExpanded = expandedKCD === signIndex;
          const isKCDCurrent = isCurrentPeriod(sign.start_date, sign.end_date);

          return (
            <div key={signIndex} style={{ marginBottom: '0.75rem' }}>
              <div
                onClick={() => toggleKCD(signIndex)}
                style={{
                  padding: '1rem',
                  backgroundColor: isKCDCurrent ? '#ede9fe' : '#f9fafb',
                  border: `2px solid ${isKCDCurrent ? '#7c3aed' : '#e5e7eb'}`,
                  borderRadius: '0.75rem',
                  cursor: 'pointer',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  transition: 'all 0.2s',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.transform = 'translateX(4px)';
                  e.currentTarget.style.boxShadow = '0 4px 6px rgba(0, 0, 0, 0.1)';
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.transform = 'translateX(0)';
                  e.currentTarget.style.boxShadow = 'none';
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  {isKCDExpanded ? <ChevronDown size={20} /> : <ChevronRight size={20} />}
                  <span style={{ fontSize: '1.5rem' }}>{SIGN_SYMBOLS[sign.sign]}</span>
                  <div>
                    <div style={{
                      fontWeight: '600',
                      fontSize: '1rem',
                      color: '#1f2937',
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.5rem',
                      flexWrap: 'wrap',
                    }}>
                      {sign.sign}
                      {sign.is_deha && (
                        <span style={{ fontSize: '0.65rem', padding: '0.1rem 0.4rem', backgroundColor: '#fca5a5', color: '#991b1b', borderRadius: '9999px', fontWeight: '700' }}>DEHA</span>
                      )}
                      {sign.is_jeeva && (
                        <span style={{ fontSize: '0.65rem', padding: '0.1rem 0.4rem', backgroundColor: '#93c5fd', color: '#1e40af', borderRadius: '9999px', fontWeight: '700' }}>JEEVA</span>
                      )}
                      {isKCDCurrent && (
                        <span style={{ fontSize: '0.75rem', color: '#7c3aed', fontWeight: 'bold' }}>
                          ● CURRENT
                        </span>
                      )}
                    </div>
                    <div style={{ fontSize: '0.875rem', color: '#6b7280' }}>
                      {formatDuration(sign.duration_years)} • Cycle {sign.cycle}
                    </div>
                  </div>
                </div>
                <div style={{ textAlign: 'right', fontSize: '0.875rem', color: '#6b7280' }}>
                  <div>{formatDate(sign.start_date)}</div>
                  <div>{formatDate(sign.end_date)}</div>
                </div>
              </div>

              {/* Sub-dashas (if expanded) */}
              {isKCDExpanded && sign.sub_dashas && (
                <div style={{ marginLeft: '2rem', marginTop: '0.5rem' }}>
                  {sign.sub_dashas.map((subDasha: any, subIndex: number) => {
                    const isSubCurrent = isCurrentPeriod(subDasha.start_date, subDasha.end_date);

                    return (
                      <div
                        key={subIndex}
                        style={{
                          padding: '0.75rem',
                          backgroundColor: isSubCurrent ? '#f5f3ff' : 'white',
                          border: `1px solid ${isSubCurrent ? '#a78bfa' : '#d1d5db'}`,
                          borderRadius: '0.5rem',
                          marginBottom: '0.5rem',
                          display: 'flex',
                          justifyContent: 'space-between',
                          alignItems: 'center',
                          fontSize: '0.875rem',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                          <span style={{ fontSize: '1.25rem' }}>{SIGN_SYMBOLS[subDasha.sign]}</span>
                          <span style={{ fontWeight: '600', color: '#1f2937' }}>
                            {subDasha.sign}
                          </span>
                          {isSubCurrent && (
                            <span style={{ fontSize: '0.7rem', color: '#7c3aed', fontWeight: 'bold' }}>● CURRENT</span>
                          )}
                        </div>
                        <div style={{ textAlign: 'right', fontSize: '0.75rem', color: '#6b7280' }}>
                          <div>{formatDate(subDasha.start_date)} - {formatDate(subDasha.end_date)}</div>
                          <div>({subDasha.duration_days} days)</div>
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
    </div>
  );
}
