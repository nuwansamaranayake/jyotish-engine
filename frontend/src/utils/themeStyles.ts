/**
 * Theme-Aware Style Utilities
 * 
 * Provides consistent styling that works with both light and dark themes.
 * Use these instead of hardcoded color values in inline styles.
 */

export type Theme = 'light' | 'dark';

// Get current theme from document
export const getCurrentTheme = (): Theme => {
  return document.documentElement.classList.contains('dark') ? 'dark' : 'light';
};

// Background colors
export const backgrounds = {
  primary: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? '#1a1a1a' : '#ffffff';
  },
  secondary: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? '#2d2d2d' : '#f9fafb';
  },
  card: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? '#2d2d2d' : '#ffffff';
  },
  hover: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? '#3d3d3d' : '#f3f4f6';
  },
};

// Text colors
export const textColors = {
  primary: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? 'rgba(255, 255, 255, 0.87)' : '#213547';
  },
  secondary: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? 'rgba(255, 255, 255, 0.6)' : '#6b7280';
  },
  muted: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? 'rgba(255, 255, 255, 0.4)' : '#9ca3af';
  },
};

// Border colors
export const borderColors = {
  default: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? '#404040' : '#e5e7eb';
  },
  light: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? '#303030' : '#f3f4f6';
  },
  dark: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' ? '#505050' : '#d1d5db';
  },
};

// Shadow utilities (lighter in dark mode)
export const shadows = {
  sm: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark' 
      ? '0 1px 2px 0 rgba(0, 0, 0, 0.5)' 
      : '0 1px 2px 0 rgba(0, 0, 0, 0.05)';
  },
  md: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark'
      ? '0 4px 6px -1px rgba(0, 0, 0, 0.5), 0 2px 4px -1px rgba(0, 0, 0, 0.3)'
      : '0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)';
  },
  lg: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark'
      ? '0 10px 15px -3px rgba(0, 0, 0, 0.5), 0 4px 6px -2px rgba(0, 0, 0, 0.3)'
      : '0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05)';
  },
  xl: (theme?: Theme) => {
    const t = theme || getCurrentTheme();
    return t === 'dark'
      ? '0 20px 25px -5px rgba(0, 0, 0, 0.5), 0 10px 10px -5px rgba(0, 0, 0, 0.3)'
      : '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)';
  },
};

// Common style objects (ready to spread into style prop)
export const commonStyles = {
  card: (theme?: Theme) => ({
    backgroundColor: backgrounds.card(theme),
    borderColor: borderColors.default(theme),
    color: textColors.primary(theme),
  }),
  
  cardWithShadow: (theme?: Theme) => ({
    backgroundColor: backgrounds.card(theme),
    borderColor: borderColors.default(theme),
    color: textColors.primary(theme),
    boxShadow: shadows.md(theme),
  }),
  
  table: (theme?: Theme) => ({
    backgroundColor: backgrounds.card(theme),
    borderColor: borderColors.default(theme),
  }),
  
  tableHeader: (theme?: Theme) => ({
    backgroundColor: backgrounds.secondary(theme),
    color: textColors.primary(theme),
    borderColor: borderColors.dark(theme),
  }),
  
  tableRow: (theme?: Theme) => ({
    borderColor: borderColors.default(theme),
  }),
  
  tableRowHover: (theme?: Theme) => ({
    backgroundColor: backgrounds.hover(theme),
  }),
};

// Helper to merge theme styles with custom styles
export const mergeStyles = (themeStyles: React.CSSProperties, customStyles: React.CSSProperties = {}): React.CSSProperties => {
  return { ...themeStyles, ...customStyles };
};

// Hook to get current theme from React context (if needed)
export const useThemeStyles = () => {
  const theme = getCurrentTheme();
  
  return {
    theme,
    backgrounds: {
      primary: backgrounds.primary(theme),
      secondary: backgrounds.secondary(theme),
      card: backgrounds.card(theme),
      hover: backgrounds.hover(theme),
    },
    textColors: {
      primary: textColors.primary(theme),
      secondary: textColors.secondary(theme),
      muted: textColors.muted(theme),
    },
    borderColors: {
      default: borderColors.default(theme),
      light: borderColors.light(theme),
      dark: borderColors.dark(theme),
    },
    shadows: {
      sm: shadows.sm(theme),
      md: shadows.md(theme),
      lg: shadows.lg(theme),
      xl: shadows.xl(theme),
    },
    commonStyles: {
      card: commonStyles.card(theme),
      cardWithShadow: commonStyles.cardWithShadow(theme),
      table: commonStyles.table(theme),
      tableHeader: commonStyles.tableHeader(theme),
      tableRow: commonStyles.tableRow(theme),
      tableRowHover: commonStyles.tableRowHover(theme),
    },
  };
};
