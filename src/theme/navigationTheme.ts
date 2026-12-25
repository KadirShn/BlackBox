import { DarkTheme } from 'expo-router';

import { colors } from './tokens';

/**
 * The navigator paints its own background on iOS. Without this theme it is the library's
 * light grey, which leaves the app's white text unreadable.
 */
export const navigationTheme = {
  ...DarkTheme,
  colors: {
    ...DarkTheme.colors,
    primary: colors.accent.primary,
    background: colors.background.primary,
    card: colors.background.elevated,
    text: colors.text.primary,
    border: colors.border.subtle,
  },
};
