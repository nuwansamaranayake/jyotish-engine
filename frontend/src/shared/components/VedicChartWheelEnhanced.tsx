import { Box } from '@mui/material';

export interface PlanetPosition {
  planet: string;
  house: number;
  sign: string;
  longitude: number;
  longitude_in_sign?: number;
  nakshatra?: { name: string; pada: number };
  retrograde?: boolean;
}

export interface HouseCusp {
  house: number;
  degree: number;
  sign: string;
}

interface Props {
  planets: PlanetPosition[];
  ascendantHouse?: number;
  houseCusps?: HouseCusp[];
  showCusps?: boolean;
  size?: number;
}

/**
 * Enhanced Parashara Light Style Vedic Chart
 * Matches professional astrology software appearance
 */
export function VedicChartWheelEnhanced({ 
  planets, 
  ascendantHouse = 1,
  houseCusps = [],
  showCusps = true,
  size = 600 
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

  // Planet abbreviations (Parashara Light style)
  const getPlanetAbbr = (planetName: string): string => {
    const abbr: Record<string, string> = {
      'Sun': 'Su',
      'Moon': 'Mo',
      'Mars': 'Ma',
      'Mercury': 'Me',
      'Jupiter': 'Ju',
      'Venus': 'Ve',
      'Saturn': 'SaR',
      'Rahu': 'Ra',
      'Ketu': 'Ke',
      'Ascendant': 'As',
      'Asc': 'As',
      'AL': 'AL',
      'UL': 'UL'
    };
    return abbr[planetName] || planetName.substring(0, 2);
  };

  // Sign abbreviations
  const getSignAbbr = (signName: string): string => {
    const signs: Record<string, string> = {
      'Aries': 'Ari', 'Taurus': 'Tau', 'Gemini': 'Gem',
      'Cancer': 'Can', 'Leo': 'Leo', 'Virgo': 'Vir',
      'Libra': 'Lib', 'Scorpio': 'Sco', 'Sagittarius': 'Sag',
      'Capricorn': 'Cap', 'Aquarius': 'Aqu', 'Pisces': 'Pis'
    };
    return signs[signName] || signName.substring(0, 3);
  };

  // Format degree:minutes
  const formatDegree = (longitude: number): string => {
    const deg = Math.floor(longitude);
    const min = Math.floor((longitude - deg) * 60);
    return `${deg.toString().padStart(2, '0')}:${min.toString().padStart(2, '0')}`;
  };

  // Get nakshatra abbreviation
  const getNakshatraAbbr = (nakshatraName?: string): string => {
    if (!nakshatraName) return '';
    const nakshatra: Record<string, string> = {
      'Ashwini': 'Ash', 'Bharani': 'Bha', 'Krittika': 'Kri',
      'Rohini': 'Roh', 'Mrigashira': 'Mri', 'Ardra': 'Ard',
      'Punarvasu': 'Pun', 'Pushya': 'Pus', 'Ashlesha': 'Asl',
      'Magha': 'Mag', 'Purva Phalguni': 'PPh', 'Uttara Phalguni': 'UPh',
      'Hasta': 'Has', 'Chitra': 'Cht', 'Swati': 'Swa',
      'Vishakha': 'Vis', 'Anuradha': 'Anu', 'Jyeshtha': 'Jye',
      'Mula': 'Mul', 'Purva Ashadha': 'PSh', 'Uttara Ashadha': 'USh',
      'Shravana': 'Shr', 'Dhanishta': 'Dha', 'Shatabhisha': 'Sha',
      'Purva Bhadrapada': 'PBh', 'Uttara Bhadrapada': 'UBh', 'Revati': 'Rev'
    };
    return nakshatra[nakshatraName] || nakshatraName.substring(0, 3);
  };

  // Planet colors (Parashara Light style)
  const getPlanetColor = (planetName: string): string => {
    const colors: Record<string, string> = {
      'Sun': '#DC143C',      // Red
      'Moon': '#4169E1',     // Royal Blue
      'Mars': '#DC143C',     // Red
      'Mercury': '#228B22',  // Forest Green
      'Jupiter': '#FF8C00',  // Dark Orange
      'Venus': '#FF1493',    // Deep Pink
      'Saturn': '#4169E1',   // Royal Blue
      'Rahu': '#8B4789',     // Purple
      'Ketu': '#696969'      // Dim Gray
    };
    return colors[planetName] || '#000000';
  };

  // House positions in diamond layout
  const getHouseGeometry = (house: number) => {
    const centerX = size / 2;
    const centerY = size / 2;
    const cellW = size / 4;
    const cellH = size / 4;

    // Define polygon points for each house
    const housePolygons: Record<number, { points: string; center: { x: number; y: number } }> = {
      // Top row triangles
      12: {
        points: `${centerX - cellW * 2},${centerY - cellH} ${centerX - cellW},${centerY - cellH * 2} ${centerX - cellW},${centerY - cellH}`,
        center: { x: centerX - cellW * 1.4, y: centerY - cellH * 1.3 }
      },
      1: {
        points: `${centerX - cellW},${centerY - cellH * 2} ${centerX + cellW},${centerY - cellH * 2} ${centerX},${centerY - cellH}`,
        center: { x: centerX, y: centerY - cellH * 1.4 }
      },
      2: {
        points: `${centerX + cellW},${centerY - cellH * 2} ${centerX + cellW * 2},${centerY - cellH} ${centerX + cellW},${centerY - cellH}`,
        center: { x: centerX + cellW * 1.4, y: centerY - cellH * 1.3 }
      },
      
      // Side triangles
      11: {
        points: `${0},${centerY} ${centerX - cellW * 2},${centerY - cellH} ${centerX - cellW * 2},${centerY + cellH}`,
        center: { x: centerX - cellW * 1.5, y: centerY }
      },
      3: {
        points: `${size},${centerY} ${centerX + cellW * 2},${centerY - cellH} ${centerX + cellW * 2},${centerY + cellH}`,
        center: { x: centerX + cellW * 1.5, y: centerY }
      },
      
      // Bottom row triangles
      10: {
        points: `${centerX - cellW * 2},${centerY + cellH} ${centerX - cellW},${centerY + cellH * 2} ${centerX - cellW},${centerY + cellH}`,
        center: { x: centerX - cellW * 1.4, y: centerY + cellH * 1.3 }
      },
      9: {
        points: `${centerX - cellW},${centerY + cellH * 2} ${centerX + cellW},${centerY + cellH * 2} ${centerX},${centerY + cellH}`,
        center: { x: centerX, y: centerY + cellH * 1.4 }
      },
      8: {
        points: `${centerX + cellW},${centerY + cellH * 2} ${centerX + cellW * 2},${centerY + cellH} ${centerX + cellW},${centerY + cellH}`,
        center: { x: centerX + cellW * 1.4, y: centerY + cellH * 1.3 }
      },
      
      // Corner squares
      7: {
        points: `${centerX - cellW},${centerY - cellH} ${centerX + cellW},${centerY - cellH} ${centerX + cellW},${centerY + cellH} ${centerX - cellW},${centerY + cellH}`,
        center: { x: centerX, y: centerY - cellH * 0.05 }
      },
      4: {
        points: `${centerX + cellW},${centerY - cellH} ${centerX + cellW * 2},${centerY - cellH} ${centerX + cellW * 2},${centerY + cellH} ${centerX + cellW},${centerY + cellH}`,
        center: { x: centerX + cellW * 1.5, y: centerY }
      },
      5: {
        points: `${centerX + cellW},${centerY + cellH} ${centerX + cellW * 2},${centerY + cellH} ${centerX + cellW * 2},${centerY + cellH * 2} ${centerX + cellW},${centerY + cellH * 2}`,
        center: { x: centerX + cellW * 1.5, y: centerY + cellH * 1.5 }
      },
      6: {
        points: `${centerX - cellW},${centerY + cellH} ${centerX + cellW},${centerY + cellH} ${centerX + cellW},${centerY + cellH * 2} ${centerX - cellW},${centerY + cellH * 2}`,
        center: { x: centerX, y: centerY + cellH * 1.5 }
      },
    };

    return housePolygons[house] || housePolygons[1];
  };

  return (
    <Box sx={{ 
      position: 'relative', 
      width: '100%',
      maxWidth: `${size}px`,
      margin: '0 auto',
      aspectRatio: '1/1',
      backgroundColor: '#F5F5DC' // Beige background like Parashara Light
    }}>
      <svg
        viewBox={`0 0 ${size} ${size}`}
        style={{
          width: '100%',
          height: '100%'
        }}
      >
        {/* Background */}
        <rect width={size} height={size} fill="#F5F5DC" />
        
        {/* Draw house polygons */}
        {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12].map(house => {
          const geom = getHouseGeometry(house);
          const isAscendant = house === ascendantHouse;
          
          return (
            <g key={`house-${house}`}>
              {/* House polygon with beige fill */}
              <polygon
                points={geom.points}
                fill="#F5F5DC"
                stroke="#2C3E50"
                strokeWidth="2"
              />
              
              {/* House number (small, top-left of house) */}
              <text
                x={geom.center.x - size * 0.08}
                y={geom.center.y - size * 0.08}
                fontSize={size * 0.025}
                fontWeight="bold"
                fill="#696969"
                textAnchor="start"
              >
                {house}
              </text>

              {/* House cusp info (if provided) - top of house */}
              {showCusps && houseCusps.length > 0 && houseCusps[house - 1] && (
                <text
                  x={geom.center.x}
                  y={geom.center.y - size * 0.11}
                  fontSize={size * 0.02}
                  fill="#666"
                  textAnchor="middle"
                >
                  {houseCusps[house - 1].degree.toFixed(2)}
                </text>
              )}

              {/* Ascendant marker */}
              {isAscendant && (
                <text
                  x={geom.center.x}
                  y={geom.center.y - size * 0.05}
                  fontSize={size * 0.035}
                  fontWeight="bold"
                  fill="#DC143C"
                  textAnchor="middle"
                >
                  As
                </text>
              )}

              {/* Planets in this house */}
              {planetsByHouse[house] && planetsByHouse[house].map((planet, idx) => {
                const yOffset = geom.center.y + (idx * size * 0.05) - (planetsByHouse[house].length > 1 ? size * 0.02 : 0);
                const abbr = getPlanetAbbr(planet.planet);
                const color = getPlanetColor(planet.planet);
                const degree = planet.longitude_in_sign !== undefined 
                  ? formatDegree(planet.longitude_in_sign)
                  : '';
                const signAbbr = getSignAbbr(planet.sign);
                const nakAbbr = getNakshatraAbbr(planet.nakshatra?.name);

                return (
                  <g key={`${house}-${planet.planet}`}>
                    {/* Planet abbreviation */}
                    <text
                      x={geom.center.x - size * 0.035}
                      y={yOffset}
                      fontSize={size * 0.032}
                      fontWeight="bold"
                      fill={color}
                      textAnchor="start"
                    >
                      {abbr}
                      {planet.retrograde && 'R'}
                    </text>
                    
                    {/* Degree */}
                    {degree && (
                      <text
                        x={geom.center.x + size * 0.015}
                        y={yOffset}
                        fontSize={size * 0.022}
                        fill="#333"
                        textAnchor="start"
                      >
                        {degree}
                      </text>
                    )}
                    
                    {/* Sign + Nakshatra */}
                    {(signAbbr || nakAbbr) && (
                      <text
                        x={geom.center.x + size * 0.015}
                        y={yOffset + size * 0.02}
                        fontSize={size * 0.018}
                        fill="#666"
                        textAnchor="start"
                      >
                        {signAbbr}
                        {nakAbbr && ` ${nakAbbr}`}
                      </text>
                    )}
                  </g>
                );
              })}
            </g>
          );
        })}

        {/* Center diamond - empty space */}
        <polygon
          points={`${size/2},${size/2 - size/4} ${size/2 + size/4},${size/2} ${size/2},${size/2 + size/4} ${size/2 - size/4},${size/2}`}
          fill="#FAFAF0"
          stroke="#2C3E50"
          strokeWidth="2"
        />
      </svg>
    </Box>
  );
}
