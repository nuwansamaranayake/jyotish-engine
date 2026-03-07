/**
 * Divisional Charts Component
 * 
 * Displays divisional charts (Vargas) with tabbed interface.
 * Shows planetary positions in D1, D9, D10, D3, D7, D12, D30, D60.
 */

import { useState, useEffect } from 'react';
import { divisionalAPI } from '../services/api';
import { PLANET_SYMBOLS } from '../types/chart.types';

interface DivisionalChartsProps {
  planetaryPositions: any;
}

export default function DivisionalCharts({ planetaryPositions }: DivisionalChartsProps) {
  const [divisionalData, setDivisionalData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedChart, setSelectedChart] = useState('D9'); // Default to Navamsa

  // All 20 Vedic divisional charts (including D5, D6, D11)
  const priorityCharts = [
    'D1',  // Rashi - Birth Chart
    'D2',  // Hora - Wealth
    'D3',  // Drekkana - Siblings
    'D4',  // Chaturthamsa - Property
    'D5',  // Panchamsa - Fame
    'D6',  // Shashtamsa - Health
    'D7',  // Saptamsa - Children
    'D9',  // Navamsa - Marriage (most important)
    'D10', // Dasamsa - Career
    'D11', // Labhamsa - Gains
    'D12', // Dwadasamsa - Parents
    'D16', // Shodasamsa - Vehicles
    'D20', // Vimshamsa - Spiritual
    'D24', // Chaturvimshamsa - Education
    'D27', // Nakshatramsa - Strengths
    'D30', // Trimsamsa - Misfortunes
    'D40', // Khavedamsa - Effects
    'D45', // Akshavedamsa - General
    'D60', // Shashtiamsa - Master chart
  ];

  useEffect(() => {
    loadDivisionalCharts();
  }, [planetaryPositions]);

  const loadDivisionalCharts = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await divisionalAPI.calculate(planetaryPositions, priorityCharts);
      setDivisionalData(data);
    } catch (err: any) {
      console.error('Failed to load divisional charts:', err);
      setError(err.response?.data?.detail || 'Failed to load divisional charts');
    } finally {
      setLoading(false);
    }
  };

  const formatDegrees = (degrees: number) => {
    const deg = Math.floor(degrees);
    const min = Math.floor((degrees - deg) * 60);
    return `${deg}° ${min}'`;
  };

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <div style={{ fontSize: '2rem', marginBottom: '1rem' }}>⏳</div>
        <div>Loading Divisional Charts...</div>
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

  if (!divisionalData || !divisionalData.divisional_charts) {
    return null;
  }

  const currentChart = divisionalData.divisional_charts[selectedChart];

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
        📊 Divisional Charts (Vargas)
      </h3>

      {/* Tabs */}
      <div style={{
        display: 'flex',
        gap: '0.5rem',
        marginBottom: '1rem',
        overflowX: 'auto',
        borderBottom: '2px solid #e5e7eb',
        paddingBottom: '0.5rem',
      }}>
        {priorityCharts.map((chartName) => {
          const chart = divisionalData.divisional_charts[chartName];
          if (!chart) return null;

          return (
            <button
              key={chartName}
              onClick={() => setSelectedChart(chartName)}
              style={{
                padding: '0.5rem 1rem',
                backgroundColor: selectedChart === chartName ? '#3b82f6' : 'white',
                color: selectedChart === chartName ? 'white' : '#374151',
                border: `1px solid ${selectedChart === chartName ? '#3b82f6' : '#d1d5db'}`,
                borderRadius: '0.375rem',
                cursor: 'pointer',
                fontSize: '0.875rem',
                fontWeight: selectedChart === chartName ? '600' : '400',
                whiteSpace: 'nowrap',
                transition: 'all 0.2s',
              }}
              onMouseEnter={(e) => {
                if (selectedChart !== chartName) {
                  e.currentTarget.style.backgroundColor = '#f3f4f6';
                }
              }}
              onMouseLeave={(e) => {
                if (selectedChart !== chartName) {
                  e.currentTarget.style.backgroundColor = 'white';
                }
              }}
            >
              {chartName}
            </button>
          );
        })}
      </div>

      {/* Chart Info */}
      {currentChart && (
        <>
          <div style={{
            padding: '0.75rem',
            backgroundColor: '#f0fdf4',
            borderRadius: '0.5rem',
            marginBottom: '1rem',
            fontSize: '0.875rem',
          }}>
            <div style={{ fontWeight: '600', marginBottom: '0.25rem' }}>
              {currentChart.full_name} ({currentChart.chart_name})
            </div>
            <div style={{ color: '#6b7280' }}>
              {currentChart.description}
            </div>
          </div>

          {/* Planetary Positions Table */}
          <div style={{ overflowX: 'auto' }}>
            <table style={{ 
              width: '100%', 
              borderCollapse: 'collapse',
              fontSize: '0.875rem'
            }}>
              <thead>
                <tr style={{ borderBottom: '2px solid #e5e7eb' }}>
                  <th style={{ padding: '0.75rem', textAlign: 'left', color: '#6b7280' }}>Planet</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left', color: '#6b7280' }}>
                    Original Rashi
                  </th>
                  <th style={{ padding: '0.75rem', textAlign: 'left', color: '#6b7280' }}>
                    {currentChart.chart_name} Rashi
                  </th>
                  <th style={{ padding: '0.75rem', textAlign: 'left', color: '#6b7280' }}>Degrees</th>
                  <th style={{ padding: '0.75rem', textAlign: 'center', color: '#6b7280' }}>R</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(currentChart.planetary_positions).map(([planetName, position]: [string, any]) => (
                  <tr key={planetName} style={{ borderBottom: '1px solid #f3f4f6' }}>
                    <td style={{ padding: '0.75rem', fontWeight: '600' }}>
                      <span style={{ color: PLANET_SYMBOLS[planetName]?.color || '#1f2937' }}>
                        {PLANET_SYMBOLS[planetName]?.symbol || ''} {planetName}
                      </span>
                    </td>
                    <td style={{ padding: '0.75rem', color: '#6b7280' }}>
                      {position.original_rashi}
                    </td>
                    <td style={{ padding: '0.75rem' }}>
                      <strong>{position.divisional_rashi_name}</strong>
                    </td>
                    <td style={{ padding: '0.75rem', fontFamily: 'monospace' }}>
                      {formatDegrees(position.divisional_longitude_in_rashi || position.degrees_in_rashi)}
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center' }}>
                      {position.is_retrograde && (
                        <span style={{ color: '#dc2626', fontWeight: 'bold' }}>R</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Chart-specific notes */}
          {selectedChart === 'D9' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D9 (Navamsa) is the most important divisional chart, showing marriage, 
              spouse qualities, and overall dharma. Planets in own sign or exalted in D9 are very powerful.
            </div>
          )}

          {selectedChart === 'D10' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D10 (Dasamsa) indicates career, profession, and achievements. 
              The 10th house lord and planets in 10th house of D10 are especially significant for career.
            </div>
          )}

          {selectedChart === 'D2' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D2 (Hora) divides each sign into two parts - Sun's hora (Leo) and Moon's hora (Cancer). 
              Shows wealth accumulation and financial prosperity. Benefics in own hora give good results.
            </div>
          )}

          {selectedChart === 'D3' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D3 (Drekkana) reveals information about siblings, courage, and short journeys. 
              Mars position is especially important for courage and valor analysis.
            </div>
          )}

          {selectedChart === 'D5' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D5 (Panchamsa) indicates fame, honor, skill and intellectual pursuits. 
              Strong planets here give recognition and expertise in their significations.
            </div>
          )}

          {selectedChart === 'D6' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D6 (Shashtamsa) reveals health issues, enemies, diseases and obstacles. 
              6th house and Mars are particularly important for health analysis in this chart.
            </div>
          )}

          {selectedChart === 'D7' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D7 (Saptamsa) indicates children and progeny matters. 
              Jupiter and 5th house analysis in D7 is crucial for children-related predictions.
            </div>
          )}

          {selectedChart === 'D11' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D11 (Labhamsa) indicates gains, income, profits and fulfillment of desires. 
              11th house and Jupiter are analyzed for financial gains and achievement of goals.
            </div>
          )}

          {selectedChart === 'D12' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D12 (Dwadasamsa) shows parents, ancestry, and past life influences. 
              Sun for father and Moon for mother are analyzed in this chart.
            </div>
          )}

          {selectedChart === 'D16' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D16 (Shodasamsa) indicates vehicles, conveyances, and material comforts. 
              Venus and 4th house are important for luxury and happiness analysis.
            </div>
          )}

          {selectedChart === 'D20' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D20 (Vimshamsa) reveals spiritual development, religious pursuits, and mantric powers. 
              Jupiter and 9th house are crucial for spiritual analysis.
            </div>
          )}

          {selectedChart === 'D24' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D24 (Chaturvimshamsa) shows education, learning, and knowledge. 
              Mercury, Jupiter, and 2nd/4th/5th houses indicate academic success.
            </div>
          )}

          {selectedChart === 'D30' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D30 (Trimsamsa) reveals misfortunes, evils, and afflictions. 
              Used for analyzing negative influences and recommending remedial measures. Malefic planets analyzed here.
            </div>
          )}

          {selectedChart === 'D60' && (
            <div style={{
              marginTop: '1rem',
              padding: '0.75rem',
              backgroundColor: '#fef3c7',
              borderRadius: '0.5rem',
              fontSize: '0.75rem',
              color: '#92400e',
            }}>
              <strong>📝 Note:</strong> D60 (Shashtiamsa) is the master chart combining all life aspects. 
              Shows past life karma and destiny. Used for fine-tuning predictions and confirming D1 results.
            </div>
          )}
        </>
      )}
    </div>
  );
}
