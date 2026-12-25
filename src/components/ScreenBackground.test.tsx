import { render, screen } from '@testing-library/react-native';
import { Platform, StyleSheet, Text } from 'react-native';

import { navigationTheme } from '@/theme/navigationTheme';
import { colors } from '@/theme/tokens';

import { renderScreenLayout } from './ScreenBackground';

const originalPlatform = Platform.OS;

function setPlatform(os: typeof Platform.OS) {
  Object.defineProperty(Platform, 'OS', { configurable: true, value: os });
}

describe('screen background', () => {
  afterEach(() => setPlatform(originalPlatform));

  it('keeps the navigator dark so light text stays readable', () => {
    expect(navigationTheme.dark).toBe(true);
    expect(navigationTheme.colors.background).toBe(colors.background.primary);
  });

  it('gives every iOS screen an opaque dark background', async () => {
    setPlatform('ios');
    await render(renderScreenLayout({ children: <Text>Desk</Text> }));
    expect(screen.getByText('Desk')).toBeTruthy();
    const root = screen.toJSON();
    if (root === null || Array.isArray(root)) throw new Error('Expected one root view');
    expect(StyleSheet.flatten(root.props.style)).toMatchObject({
      flex: 1,
      backgroundColor: colors.background.primary,
    });
  });

  it('leaves Android screens as they are', () => {
    setPlatform('android');
    const child = <Text>Desk</Text>;
    expect(renderScreenLayout({ children: child })).toBe(child);
  });
});
