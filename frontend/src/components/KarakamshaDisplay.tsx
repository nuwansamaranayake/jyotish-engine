/**
 * Karakamsha Chart Display Component
 * 
 * Displays the Karakamsha chart - Soul's purpose chart based on Atmakaraka's D9 position.
 * Shows:
 * - Atmakaraka (soul significator) information
 * - Karakamsha Lagna (ascendant from Atmakaraka's D9 sign)
 * - All Charakarakas (Jaimini significators)
 * - Planetary positions relative to Karakamsha Lagna
 */

import React from 'react';
import { Star, TrendingUp, Target } from 'lucide-react';

interface KarakamshaDisplayProps {
  karakamshaData: any;
}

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

const KARAKA_MEANINGS: { [key: string]: string } = {
  'Atmakaraka': 'Soul, Self, Overall Life Purpose',
  'Amatyakaraka': 'Career, Minister, Profession',
  'Bhratrikaraka': 'Siblings, Courage, Initiatives',
  'Matrikaraka': 'Mother, Property, Comforts',
  'Putrakaraka': 'Children, Creativity, Intelligence',
  'Gnatikaraka': 'Enemies, Obstacles, Health Issues',
  'Darakaraka': 'Spouse, Partnerships, Marriage',
};

export default function KarakamshaDisplay({ karakamshaData }: KarakamshaDisplayProps) {
  if (!karakamshaData) {
    return null;
  }

  const formatDegree = (degrees: number) => {
    const deg = Math.floor(degrees);
    const min = Math.floor((degrees - deg) * 60);
    return `${deg}°${min}'`;
  };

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
        background: 'linear-gradient(135deg, #f59e0b 0%, #d97706 100%)',
        padding: '2rem',
        color: 'white',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', marginBottom: '0.5rem' }}>
          <Target size={32} />
          <div>
            <h2 style={{
              fontSize: '2rem',
              fontWeight: 'bold',
              margin: 0,
            }}>
              Karakamsha Chart
            </h2>
            <p style={{
              fontSize: '0.875rem',
              opacity: 0.9,
              margin: '0.25rem 0 0 0',
            }}>
              Soul's Purpose & Karmic Patterns
            </p>
          </div>
        </div>
      </div>

      {/* Content */}
      <div style={{ padding: '2rem' }}>
        {/* Description */}
        <div style={{
          padding: '1rem',
          backgroundColor: '#fffbeb',
          borderRadius: '0.75rem',
          marginBottom: '2rem',
          border: '1px solid #fde68a',
        }}>
          <p style={{
            fontSize: '0.875rem',
            color: '#92400e',
            margin: 0,
          }}>
            {karakamshaData.description}
          </p>
        </div>

        {/* Atmakaraka Section */}
        <div style={{
          background: 'linear-gradient(135deg, #fef3c7 0%, #fde68a 100%)',
          padding: '1.5rem',
          borderRadius: '1rem',
          marginBottom: '2rem',
          border: '2px solid #f59e0b',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
            <Star size={24} style={{ color: '#92400e' }} />
            <h3 style={{ fontSize: '1.25rem', fontWeight: '600', color: '#92400e', margin: 0 }}>
              Atmakaraka - Soul Significator
            </h3>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.5rem' }}>
            <div>
              <div style={{ fontSize: '0.75rem', color: '#92400e', marginBottom: '0.5rem' }}>Planet</div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <span style={{ fontSize: '2rem' }}>{PLANET_SYMBOLS[karakamshaData.atmakaraka.planet]}</span>
                <span style={{
                  fontSize: '1.5rem',
                  fontWeight: 'bold',
                  color: PLANET_COLORS[karakamshaData.atmakaraka.planet],
                }}>
                  {karakamshaData.atmakaraka.planet}
                </span>
              </div>
            </div>

            <div>
              <div style={{ fontSize: '0.75rem', color: '#92400e', marginBottom: '0.5rem' }}>D1 Position</div>
              <div style={{ fontWeight: '600', color: '#78350f' }}>
                {formatDegree(karakamshaData.atmakaraka.degree_in_sign)} {karakamshaData.atmakaraka.rashi}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#92400e', marginTop: '0.25rem' }}>
                {karakamshaData.atmakaraka.nakshatra}
              </div>
            </div>

            <div>
              <div style={{ fontSize: '0.75rem', color: '#92400e', marginBottom: '0.5rem' }}>
                Karakamsha Lagna (D9)
              </div>
              <div style={{ fontSize: '1.25rem', fontWeight: 'bold', color: '#78350f' }}>
                {karakamshaData.karakamsha_lagna.sign_name}
              </div>
              <div style={{ fontSize: '0.75rem', color: '#92400e', marginTop: '0.25rem' }}>
                Sign #{karakamshaData.karakamsha_lagna.sign_number}
              </div>
            </div>
          </div>

          <div style={{
            marginTop: '1rem',
            padding: '0.75rem',
            backgroundColor: 'rgba(255, 255, 255, 0.5)',
            borderRadius: '0.5rem',
            fontSize: '0.875rem',
            color: '#92400e',
          }}>
            <strong>Meaning:</strong> The Atmakaraka represents your soul's deepest desires and primary karmic lessons in this lifetime. 
            Your Atmakaraka {karakamshaData.atmakaraka.planet} in the sign of {karakamshaData.karakamsha_lagna.sign_name} (in D9) 
            reveals your spiritual path and inner motivations.
          </div>
        </div>

        {/* Charakarakas Section */}
        <div style={{ marginBottom: '2rem' }}>
          <h3 style={{
            fontSize: '1.125rem',
            fontWeight: '600',
            marginBottom: '1rem',
            color: '#1f2937',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem',
          }}>
            <TrendingUp size={20} />
            Charakarakas (Jaimini Significators)
          </h3>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '1rem' }}>
            {Object.entries(karakamshaData.charakarakas).map(([karakaName, karakaData]: [string, any]) => (
              <div
                key={karakaName}
                style={{
                  padding: '1rem',
                  backgroundColor: '#f9fafb',
                  borderRadius: '0.75rem',
                  border: '1px solid #e5e7eb',
                  transition: 'all 0.2s',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.backgroundColor = '#f3f4f6';
                  e.currentTarget.style.transform = 'translateY(-2px)';
                  e.currentTarget.style.boxShadow = '0 4px 6px rgba(0, 0, 0, 0.1)';
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.backgroundColor = '#f9fafb';
                  e.currentTarget.style.transform = 'translateY(0)';
                  e.currentTarget.style.boxShadow = 'none';
                }}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '0.5rem' }}>
                  <div>
                    <div style={{ fontSize: '0.875rem', fontWeight: '600', color: '#1f2937', marginBottom: '0.25rem' }}>
                      {karakaName}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: '#6b7280' }}>
                      {KARAKA_MEANINGS[karakaName]}
                    </div>
                  </div>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
                    <span style={{ fontSize: '1.25rem' }}>{PLANET_SYMBOLS[karakaData.planet]}</span>
                    <span style={{
                      fontSize: '0.875rem',
                      fontWeight: '600',
                      color: PLANET_COLORS[karakaData.planet],
                    }}>
                      {karakaData.planet}
                    </span>
                  </div>
                </div>
                <div style={{ fontSize: '0.75rem', color: '#6b7280' }}>
                  {formatDegree(karakaData.degree_in_sign)} in sign
                </div>
              </div>
            ))}
          </div>

          <div style={{
            marginTop: '1rem',
            padding: '0.75rem',
            backgroundColor: '#f0f9ff',
            borderRadius: '0.5rem',
            fontSize: '0.75rem',
            color: '#1e40af',
          }}>
            <strong>Note:</strong> Charakarakas are ordered by degree within sign (highest to lowest). 
            Each karaka represents a specific life area and reveals which planets govern those domains in your chart.
          </div>
        </div>

        {/* Planetary Positions in Karakamsha */}
        <div>
          <h3 style={{
            fontSize: '1.125rem',
            fontWeight: '600',
            marginBottom: '1rem',
            color: '#1f2937',
          }}>
            Planetary Positions from Karakamsha Lagna
          </h3>

          <div style={{ overflowX: 'auto' }}>
            <table style={{
              width: '100%',
              borderCollapse: 'collapse',
              fontSize: '0.875rem',
            }}>
              <thead>
                <tr style={{ borderBottom: '2px solid #e5e7eb', backgroundColor: '#f9fafb' }}>
                  <th style={{ padding: '0.75rem', textAlign: 'left', color: '#6b7280', fontWeight: '600' }}>
                    Planet
                  </th>
                  <th style={{ padding: '0.75rem', textAlign: 'left', color: '#6b7280', fontWeight: '600' }}>
                    D1 Sign
                  </th>
                  <th style={{ padding: '0.75rem', textAlign: 'left', color: '#6b7280', fontWeight: '600' }}>
                    D9 Sign
                  </th>
                  <th style={{ padding: '0.75rem', textAlign: 'center', color: '#6b7280', fontWeight: '600' }}>
                    House from Karakamsha
                  </th>
                  <th style={{ padding: '0.75rem', textAlign: 'center', color: '#6b7280', fontWeight: '600' }}>
                    R
                  </th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(karakamshaData.planetary_positions).map(([planetName, position]: [string, any]) => (
                  <tr key={planetName} style={{ borderBottom: '1px solid #f3f4f6' }}>
                    <td style={{ padding: '0.75rem' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                        <span style={{ fontSize: '1.25rem' }}>{PLANET_SYMBOLS[planetName]}</span>
                        <span style={{ fontWeight: '600', color: PLANET_COLORS[planetName] }}>
                          {planetName}
                        </span>
                      </div>
                    </td>
                    <td style={{ padding: '0.75rem', color: '#6b7280' }}>
                      {position.original_d1_rashi}
                    </td>
                    <td style={{ padding: '0.75rem' }}>
                      <strong>{position.d9_rashi_name}</strong>
                      <div style={{ fontSize: '0.75rem', color: '#9ca3af' }}>
                        {formatDegree(position.d9_degrees_in_rashi)}
                      </div>
                    </td>
                    <td style={{ padding: '0.75rem', textAlign: 'center' }}>
                      <span style={{
                        padding: '0.25rem 0.5rem',
                        backgroundColor: '#dbeafe',
                        color: '#1e40af',
                        borderRadius: '0.375rem',
                        fontWeight: '600',
                      }}>
                        H{position.house_from_karakamsha}
                      </span>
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

          <div style={{
            marginTop: '1rem',
            padding: '1rem',
            background: 'linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%)',
            borderRadius: '0.75rem',
            border: '1px solid #bbf7d0',
          }}>
            <div style={{ fontSize: '0.875rem', color: '#166534', marginBottom: '0.5rem' }}>
              <strong>🔍 How to Read:</strong>
            </div>
            <ul style={{ fontSize: '0.8125rem', color: '#166534', margin: '0', paddingLeft: '1.5rem' }}>
              <li>The <strong>Karakamsha Lagna</strong> is {karakamshaData.karakamsha_lagna.sign_name}, 
                which is the D9 sign of your Atmakaraka {karakamshaData.atmakaraka.planet}</li>
              <li>All planets are positioned <strong>relative to this Karakamsha Lagna</strong>, showing their 
                influence on your soul's journey</li>
              <li>Houses from Karakamsha reveal deeper karmic patterns and spiritual themes</li>
              <li>Planets in the 1st house from Karakamsha strongly influence your soul's purpose</li>
              <li>This chart is used extensively in Jaimini astrology for understanding spiritual evolution</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
