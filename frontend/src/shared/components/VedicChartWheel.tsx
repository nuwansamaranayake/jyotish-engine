import { Box } from '@mui/material';

export interface PlanetPosition {
  planet: string;
  house: number;
  sign: string;
  longitude: number;
  retrograde?: boolean;
}

interface Props {
  planets: PlanetPosition[];
  ascendantHouse?: number; // Which house is the ascendant (default 1)
  showAspects?: boolean;
  size?: number;
}

/**
 * True North Indian Style Vedic Chart Wheel
 * 
 * Layout (houses are FIXED):
 *        [12]  [1]  [2]  [3]
 *        [11]  ◇◇◇◇◇◇  [4]
 *        [10]  ◇◇◇◇◇◇  [5]
 *        [9]   [8]  [7]  [6]
 * 
 * House 1 is always at top-center
 * Count counter-clockwise from house 1
 */
export function VedicChartWheel({ 
  planets, 
  ascendantHouse = 1,
  showAspects = false,
  size = 400 
}: Props) {
  
  // Group planets by house
  const planetsByHouse: Record<number, PlanetPosition[]> = {};
  planets.forEach(planet => {
    const house = planet.house;
    if (!planetsByHouse[house]) {
      planetsByHouse[house] = [];
    }
    planetsByHouse[house].push(planet);
  });

  // Get planet symbol
  const getPlanetSymbol = (planetName: string): string => {
    const symbols: Record<string, string> = {
      'Sun': '☉',
      'Moon': '☽',
      'Mars': '♂',
      'Mercury': '☿',
      'Jupiter': '♃',
      'Venus': '♀',
      'Saturn': '♄',
      'Rahu': '☊',
      'Ketu': '☋',
      'Ascendant': 'As',
      'Asc': 'As'
    };
    return symbols[planetName] || planetName.substring(0, 2);
  };

  // North Indian chart house positions (diamond layout)
  // Returns x, y coordinates for center of each house
  const getHousePosition = (house: number): { x: number; y: number; width: number; height: number } => {
    const centerX = size / 2;
    const centerY = size / 2;
    const cellWidth = size / 4;
    const cellHeight = size / 4;

    // Diamond pattern - houses are FIXED positions
    const positions: Record<number, { x: number; y: number }> = {
      // Top row
      12: { x: centerX - cellWidth * 1.5, y: centerY - cellHeight * 1.5 },
      1:  { x: centerX - cellWidth * 0.5, y: centerY - cellHeight * 1.5 },
      2:  { x: centerX + cellWidth * 0.5, y: centerY - cellHeight * 1.5 },
      3:  { x: centerX + cellWidth * 1.5, y: centerY - cellHeight * 1.5 },
      
      // Middle rows
      11: { x: centerX - cellWidth * 1.5, y: centerY - cellHeight * 0.5 },
      4:  { x: centerX + cellWidth * 1.5, y: centerY - cellHeight * 0.5 },
      
      10: { x: centerX - cellWidth * 1.5, y: centerY + cellHeight * 0.5 },
      5:  { x: centerX + cellWidth * 1.5, y: centerY + cellHeight * 0.5 },
      
      // Bottom row
      9:  { x: centerX - cellWidth * 1.5, y: centerY + cellHeight * 1.5 },
      8:  { x: centerX - cellWidth * 0.5, y: centerY + cellHeight * 1.5 },
      7:  { x: centerX + cellWidth * 0.5, y: centerY + cellHeight * 1.5 },
      6:  { x: centerX + cellWidth * 1.5, y: centerY + cellHeight * 1.5 },
    };

    const pos = positions[house];
    return {
      x: pos.x,
      y: pos.y,
      width: cellWidth,
      height: cellHeight
    };
  };

  // Draw the diamond grid structure
  const drawGrid = () => {
    const lines: JSX.Element[] = [];
    const centerX = size / 2;
    const centerY = size / 2;
    const cellWidth = size / 4;
    const cellHeight = size / 4;

    // Outer diamond
    const outerPoints = [
      { x: centerX, y: 0 },                              // Top
      { x: size, y: centerY },                           // Right
      { x: centerX, y: size },                           // Bottom
      { x: 0, y: centerY },                              // Left
    ];

    lines.push(
      <polygon
        key="outer-diamond"
        points={outerPoints.map(p => `${p.x},${p.y}`).join(' ')}
        fill="none"
        stroke="#2c3e50"
        strokeWidth="3"
      />
    );

    // Horizontal lines
    lines.push(
      <line key="h1" x1={0} y1={centerY - cellHeight} x2={size} y2={centerY - cellHeight} stroke="#34495e" strokeWidth="2" />,
      <line key="h2" x1={0} y1={centerY + cellHeight} x2={size} y2={centerY + cellHeight} stroke="#34495e" strokeWidth="2" />
    );

    // Vertical lines
    lines.push(
      <line key="v1" x1={centerX - cellWidth} y1={0} x2={centerX - cellWidth} y2={size} stroke="#34495e" strokeWidth="2" />,
      <line key="v2" x1={centerX + cellWidth} y1={0} x2={centerX + cellWidth} y2={size} stroke="#34495e" strokeWidth="2" />
    );

    // Inner diamond (center empty space)
    const innerPoints = [
      { x: centerX, y: centerY - cellHeight },           // Top
      { x: centerX + cellWidth, y: centerY },            // Right
      { x: centerX, y: centerY + cellHeight },           // Bottom
      { x: centerX - cellWidth, y: centerY },            // Left
    ];

    lines.push(
      <polygon
        key="inner-diamond"
        points={innerPoints.map(p => `${p.x},${p.y}`).join(' ')}
        fill="#f8f9fa"
        stroke="#34495e"
        strokeWidth="2"
      />
    );

    return lines;
  };

  return (
    <Box sx={{ 
      position: 'relative', 
      width: '100%', 
      maxWidth: `${size}px`,
      margin: '0 auto',
      aspectRatio: '1/1'
    }}>
      <svg
        viewBox={`0 0 ${size} ${size}`}
        style={{
          width: '100%',
          height: '100%',
          backgroundColor: '#ffffff'
        }}
      >
        {/* Draw grid structure */}
        {drawGrid()}

        {/* Draw house numbers */}
        {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map(house => {
          const pos = getHousePosition(house);
          const isAscendant = house === ascendantHouse;
          
          return (
            <g key={`house-${house}`}>
              {/* House number */}
              <text
                x={pos.x}
                y={pos.y - pos.height * 0.35}
                fontSize={size * 0.035}
                fontWeight="bold"
                fill={isAscendant ? '#e74c3c' : '#7f8c8d'}
                textAnchor="middle"
              >
                {house}
              </text>

              {/* Ascendant marker */}
              {isAscendant && (
                <text
                  x={pos.x}
                  y={pos.y - pos.height * 0.25}
                  fontSize={size * 0.03}
                  fontWeight="bold"
                  fill="#e74c3c"
                  textAnchor="middle"
                >
                  Asc
                </text>
              )}

              {/* Planets in this house */}
              {planetsByHouse[house] && planetsByHouse[house].map((planet, idx) => {
                const yOffset = pos.y - pos.height * 0.05 + (idx * size * 0.045);
                const symbol = getPlanetSymbol(planet.planet);
                const isRetrograde = planet.retrograde;

                return (
                  <g key={`${house}-${planet.planet}`}>
                    <text
                      x={pos.x}
                      y={yOffset}
                      fontSize={size * 0.04}
                      fontWeight="600"
                      fill={planet.planet === 'Sun' ? '#f39c12' : 
                            planet.planet === 'Moon' ? '#3498db' :
                            planet.planet === 'Mars' ? '#e74c3c' :
                            planet.planet === 'Mercury' ? '#2ecc71' :
                            planet.planet === 'Jupiter' ? '#f1c40f' :
                            planet.planet === 'Venus' ? '#e91e63' :
                            planet.planet === 'Saturn' ? '#34495e' :
                            planet.planet === 'Rahu' ? '#8e44ad' :
                            planet.planet === 'Ketu' ? '#95a5a6' : '#2c3e50'}
                      textAnchor="middle"
                      style={{ cursor: 'pointer' }}
                    >
                      {symbol}
                      {isRetrograde && '℞'}
                    </text>
                    
                    {/* Planet name on hover (title) */}
                    <title>{planet.planet} in {planet.sign}{isRetrograde ? ' (R)' : ''}</title>
                  </g>
                );
              })}
            </g>
          );
        })}

        {/* Center label */}
        <text
          x={size / 2}
          y={size / 2}
          fontSize={size * 0.04}
          fontWeight="bold"
          fill="#7f8c8d"
          textAnchor="middle"
          dominantBaseline="middle"
        >
          Rasi
        </text>
      </svg>
    </Box>
  );
}
