import { IconButton } from '@mui/material';
import { Brightness4, Brightness7 } from '@mui/icons-material';
import { useTheme } from '@/contexts/ThemeContext';

export default function ThemeToggle() {
  const { isDark, toggleTheme } = useTheme();
  
  return (
    <IconButton color="inherit" onClick={toggleTheme}>
      {isDark ? <Brightness7 /> : <Brightness4 />}
    </IconButton>
  );
}
