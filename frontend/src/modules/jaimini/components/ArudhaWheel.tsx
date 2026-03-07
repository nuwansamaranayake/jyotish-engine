import { Box } from '@mui/material';
import type { ArudhaPada } from '../types/arudha';

interface Props {
  arudhas: Array<{ key: string; data: ArudhaPada }>;
  selectedArudha: string | null;
  onSelectArudha: (key: string) => void;
}

export function ArudhaWheel({ arudhas, selectedArudha, onSelectArudha }: Props) {
  // Map houses to which Arudhas fall in them
  const houseToArudhas: Record<number, string[]> = {};

  arudhas.forEach(({ key, data }) => {
    const house = data.arudha_pada_house;
    if (!houseToArudhas[house]) {
      houseToArudhas[house] = [];
    }
    houseToArudhas[house].push(key);
  });

  // North Indian Vedic chart layout
  const getHousePosition = (house: number) => {
    const positions: Record<number, { row: number; col: number }> = {
      12: { row: 0, col: 0 },
      1: { row: 0, col: 1 },
      2: { row: 0, col: 2 },
      3: { row: 0, col: 3 },
      11: { row: 1, col: 0 },
      4: { row: 1, col: 3 },
      10: { row: 2, col: 0 },
      5: { row: 2, col: 3 },
      9: { row: 3, col: 0 },
      8: { row: 3, col: 1 },
      7: { row: 3, col: 2 },
      6: { row: 3, col: 3 },
    };
    return positions[house];
  };

  const cellSize = 100;

  return (
    <Box sx={{ position: 'relative', width: '100%', paddingTop: '100%' }}>
      <svg
        viewBox="0 0 400 400"
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          width: '100%',
          height: '100%'
        }}
      >
        {/* Draw grid */}
        {Array.from({ length: 12 }, (_, i) => i + 1).map((house) => {
          const pos = getHousePosition(house);
          const x = pos.col * cellSize;
          const y = pos.row * cellSize;

          const arudhasInHouse = houseToArudhas[house] || [];
          const isSelected = arudhasInHouse.includes(selectedArudha || '');

          return (
            <g key={house}>
              {/* House cell */}
              <rect
                x={x}
                y={y}
                width={cellSize}
                height={cellSize}
                fill={isSelected ? '#e3f2fd' : 'white'}
                stroke="#333"
                strokeWidth="2"
                style={{ cursor: 'pointer' }}
                onClick={() => {
                  if (arudhasInHouse.length > 0) {
                    onSelectArudha(arudhasInHouse[0]);
                  }
                }}
              />

              {/* House number */}
              <text
                x={x + 10}
                y={y + 20}
                fontSize="12"
                fill="#666"
                fontWeight="bold"
              >
                {house}
              </text>

              {/* Arudhas in this house */}
              {arudhasInHouse.map((arudhaKey, idx) => (
                <text
                  key={arudhaKey}
                  x={x + 30}
                  y={y + 40 + idx * 20}
                  fontSize="14"
                  fontWeight="bold"
                  fill={arudhaKey === 'AL' ? '#1976d2' : '#333'}
                  style={{ cursor: 'pointer' }}
                  onClick={(e) => {
                    e.stopPropagation();
                    onSelectArudha(arudhaKey);
                  }}
                >
                  {arudhaKey}
                </text>
              ))}
            </g>
          );
        })}

        {/* Diagonal cross (optional) */}
        <line x1="0" y1="0" x2="400" y2="400" stroke="#ccc" strokeWidth="1" />
        <line x1="400" y1="0" x2="0" y2="400" stroke="#ccc" strokeWidth="1" />
      </svg>
    </Box>
  );
}
