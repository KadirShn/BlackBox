import type { ReactElement } from 'react';
import { Platform, StyleSheet, View } from 'react-native';

import { colors } from '@/theme/tokens';

import { InvestigationBackdrop } from './InvestigationBackdrop';

/**
 * iOS covers the backdrop behind the navigator with an opaque container, and see-through
 * screens would overlap while they slide. There each screen carries its own backdrop.
 */
export function renderScreenLayout({ children }: { children: ReactElement }): ReactElement {
  if (Platform.OS !== 'ios') return children;
  return (
    <View style={styles.screen}>
      <InvestigationBackdrop />
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, overflow: 'hidden', backgroundColor: colors.background.primary },
});
