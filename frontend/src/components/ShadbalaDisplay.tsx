/**
 * Shadbala Display Component
 * 
 * Shows planetary strengths with NUMERICAL values (Rupas) and text labels
 * Includes visual strength bars and detailed breakdown
 */

import { useState } from 'react';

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

interface ShadbalaData {
  planets: PlanetStrength[];
  required_strengths: { [planet: string]: number };
}

interface ShadbalaDisplayProps {
  shadbala: ShadbalaData;
}

export default function ShadbalaDisplay({ shadbala }: ShadbalaDisplayProps) {
  const [expandedPlanet, setExpandedPlanet] = useState<string | null>(null);

  const getStrengthColor = (ratio: number) => {
    if (ratio >= 1.3) return { bg: '#dcfce7', border: '#86efac', text: '#166534' };
    if (ratio >= 1.0) return { bg: '#dbeafe', border: '#93c5fd', text: '#1e40af' };
    if (ratio >= 0.8) return { bg: '#fef3c7', border: '#fde68a', text: '#92400e' };
    return { bg: '#fee2e2', border: '#fca5a5', text: '#991b1b' };
  };

  const getStrengthBarWidth = (ratio: number) => {
    return Math.min(100, ratio * 100);
  };

  return (
    <div style={{
      padding: '2rem',
      borderBottom: '1px solid #e5e7eb',
    }}>
      {/* Header */}
      <div style={{
        display: 'flex',
        alignItems: 'center',
        marginBottom: '2rem'
      }}>
        <div style={{
          width: '3rem',
          height: '3rem',
          backgroundColor: '#fef3c7',
          borderRadius: '50%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: '1.5rem',
          marginRight: '1rem'
        }}>💪</div>
        <div>
          <h3 style={{ 
            fontSize: '1.5rem', 
            fontWeight: 'bold', 
            margin: 0,
            color: '#1f2937',
          }}>
            Shadbala - Planetary Strengths
          </h3>
          <p style={{
            fontSize: '0.875rem',
            color: '#6b7280',
            margin: 0,
            marginTop: '0.25rem'
          }}>
            Strength values in Rupas (ratio = actual/required)
          </p>
        </div>
      </div>

      {/* Planet Strength Cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
        gap: '1.5rem',
      }}>
        {shadbala.planets.map((planetStrength) => {
          const colors = getStrengthColor(planetStrength.strength_ratio);
          const barWidth = getStrengthBarWidth(planetStrength.strength_ratio);
          const isExpanded = expandedPlanet === planetStrength.planet;

          return (
            <div
              key={planetStrength.planet}
              style={{
                backgroundColor: 'white',
                borderRadius: '0.75rem',
                border: `2px solid ${colors.border}`,
                overflow: 'hidden',
                transition: 'all 0.3s',
                cursor: 'pointer',
              }}
              onClick={() => setExpandedPlanet(isExpanded ? null : planetStrength.planet)}
            >
              {/* Card Header */}
              <div style={{
                padding: '1.25rem',
                backgroundColor: colors.bg,
              }}>
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'flex-start',
                  marginBottom: '1rem'
                }}>
                  <div>
                    <div style={{
                      fontSize: '1.125rem',
                      fontWeight: 'bold',
                      color: colors.text,
                      marginBottom: '0.25rem'
                    }}>
                      {planetStrength.planet}
                    </div>
                    <div style={{
                      fontSize: '0.75rem',
                      color: colors.text,
                      opacity: 0.8,
                      fontWeight: '600'
                    }}>
                      {planetStrength.strength_level}
                    </div>
                  </div>
                  <div style={{
                    textAlign: 'right'
                  }}>
                    <div style={{
                      fontSize: '1.75rem',
                      fontWeight: 'bold',
                      color: colors.text,
                      fontFamily: 'monospace'
                    }}>
                      {planetStrength.total_strength.toFixed(2)}
                    </div>
                    <div style={{
                      fontSize: '0.75rem',
                      color: colors.text,
                      opacity: 0.8
                    }}>
                      Rupas
                    </div>
                  </div>
                </div>

                {/* Strength Bar */}
                <div style={{
                  marginBottom: '0.75rem'
                }}>
                  <div style={{
                    backgroundColor: 'white',
                    borderRadius: '0.5rem',
                    height: '1.5rem',
                    overflow: 'hidden',
                    position: 'relative'
                  }}>
                    <div style={{
                      backgroundColor: colors.border,
                      height: '100%',
                      width: `${barWidth}%`,
                      transition: 'width 0.5s',
                      borderRadius: '0.5rem'
                    }} />
                    <div style={{
                      position: 'absolute',
                      top: 0,
                      left: 0,
                      right: 0,
                      bottom: 0,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontSize: '0.75rem',
                      fontWeight: '600',
                      color: '#1f2937'
                    }}>
                      Ratio: {planetStrength.strength_ratio.toFixed(2)}
                    </div>
                  </div>
                </div>

                {/* Required vs Actual */}
                <div style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  fontSize: '0.75rem',
                  color: colors.text
                }}>
                  <span>Required: {planetStrength.required_strength} Rupas</span>
                  <span>{barWidth.toFixed(0)}% of required</span>
                </div>
              </div>

              {/* Expandable Breakdown */}
              {isExpanded && (
                <div style={{
                  padding: '1.25rem',
                  backgroundColor: '#f9fafb',
                  borderTop: '1px solid #e5e7eb'
                }}>
                  <div style={{
                    fontSize: '0.875rem',
                    fontWeight: '600',
                    color: '#374151',
                    marginBottom: '1rem'
                  }}>
                    Shadbala Components:
                  </div>
                  
                  {/* Component Breakdown */}
                  <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
                    <BreakdownItem 
                      label="Sthana Bala" 
                      value={planetStrength.breakdown.sthana_bala}
                      description="Positional strength"
                    />
                    <BreakdownItem 
                      label="Dig Bala" 
                      value={planetStrength.breakdown.dig_bala}
                      description="Directional strength"
                    />
                    <BreakdownItem 
                      label="Kala Bala" 
                      value={planetStrength.breakdown.kala_bala}
                      description="Temporal strength"
                    />
                    <BreakdownItem 
                      label="Chesta Bala" 
                      value={planetStrength.breakdown.chesta_bala}
                      description="Motional strength"
                    />
                    <BreakdownItem 
                      label="Naisargika Bala" 
                      value={planetStrength.breakdown.naisargika_bala}
                      description="Natural strength"
                    />
                    <BreakdownItem 
                      label="Drik Bala" 
                      value={planetStrength.breakdown.drik_bala}
                      description="Aspectual strength"
                    />
                  </div>

                  {/* Interpretation */}
                  <div style={{
                    marginTop: '1rem',
                    padding: '0.75rem',
                    backgroundColor: 'white',
                    borderRadius: '0.5rem',
                    fontSize: '0.75rem',
                    color: '#6b7280',
                    lineHeight: '1.5'
                  }}>
                    💡 {planetStrength.interpretation}
                  </div>
                </div>
              )}

              {/* Click indicator */}
              <div style={{
                padding: '0.5rem',
                textAlign: 'center',
                backgroundColor: colors.bg,
                fontSize: '0.75rem',
                color: colors.text,
                fontWeight: '600',
                opacity: 0.7
              }}>
                {isExpanded ? '▲ Click to collapse' : '▼ Click for breakdown'}
              </div>
            </div>
          );
        })}
      </div>

      {/* Legend */}
      <div style={{
        marginTop: '2rem',
        padding: '1.5rem',
        backgroundColor: '#f8fafc',
        borderRadius: '0.75rem',
        border: '1px solid #e2e8f0'
      }}>
        <div style={{
          fontSize: '0.875rem',
          fontWeight: '600',
          color: '#374151',
          marginBottom: '1rem'
        }}>
          Understanding Shadbala:
        </div>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
          gap: '0.75rem',
          fontSize: '0.75rem',
          color: '#6b7280'
        }}>
          <div>
            <span style={{ color: '#166534', fontWeight: '600' }}>● Very Strong:</span> Ratio ≥ 1.3
          </div>
          <div>
            <span style={{ color: '#1e40af', fontWeight: '600' }}>● Strong:</span> Ratio ≥ 1.0
          </div>
          <div>
            <span style={{ color: '#92400e', fontWeight: '600' }}>● Moderate:</span> Ratio ≥ 0.8
          </div>
          <div>
            <span style={{ color: '#991b1b', fontWeight: '600' }}>● Weak:</span> Ratio &lt; 0.8
          </div>
        </div>
        <div style={{
          marginTop: '0.75rem',
          paddingTop: '0.75rem',
          borderTop: '1px solid #e2e8f0',
          fontSize: '0.75rem',
          color: '#6b7280'
        }}>
          <strong>Note:</strong> Shadbala measures six types of planetary strength. 
          A ratio above 1.0 means the planet exceeds its required strength and will give good results.
        </div>
      </div>
    </div>
  );
}

// Helper component for breakdown items
function BreakdownItem({ label, value, description }: { label: string; value: number; description: string }) {
  const percentage = (value / 12) * 100; // Assuming max total is ~12

  return (
    <div>
      <div style={{
        display: 'flex',
        justifyContent: 'space-between',
        marginBottom: '0.25rem',
        fontSize: '0.75rem'
      }}>
        <span style={{ color: '#374151', fontWeight: '600' }}>{label}</span>
        <span style={{ fontFamily: 'monospace', color: '#1f2937' }}>{value.toFixed(3)}</span>
      </div>
      <div style={{
        height: '0.5rem',
        backgroundColor: '#e5e7eb',
        borderRadius: '0.25rem',
        overflow: 'hidden'
      }}>
        <div style={{
          height: '100%',
          backgroundColor: '#3b82f6',
          width: `${Math.min(100, percentage)}%`,
          borderRadius: '0.25rem'
        }} />
      </div>
      <div style={{
        fontSize: '0.65rem',
        color: '#9ca3af',
        marginTop: '0.125rem'
      }}>
        {description}
      </div>
    </div>
  );
}
