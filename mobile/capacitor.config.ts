import type { CapacitorConfig } from '@capacitor/cli';

// The Android copy hook also covers untargeted Capacitor syncs.
const androidTarget = process.argv.slice(2).includes('android');

const config: CapacitorConfig = {
  appId: androidTarget ? 'de.aplussolution.loungeplus' : 'de.aplussolution.samscard',
  appName: androidTarget ? 'LoungePlus Rewards' : 'Sams Club Lounge',
  webDir: androidTarget ? 'www-android' : 'www',
  backgroundColor: androidTarget ? '#201329' : '#05030b',
  server: {
    url: 'https://app.samsclublounge.de',
    cleartext: false,
    allowNavigation: ['app.samsclublounge.de'],
  },
  plugins: {
    PushNotifications: {
      presentationOptions: ['badge', 'sound', 'alert', 'banner', 'list'],
    },
  },
  ios: {
    // Prevent WKWebView from changing its safe-area/content inset after the
    // first frame. That relayout was visible as a small page expanding to
    // full size during cold start on iPhone.
    contentInset: 'never',
    preferredContentMode: 'mobile',
    zoomEnabled: false,
  },
  android: {
    ...(androidTarget ? { appendUserAgent: 'LoungeRewardsAndroid/1' } : {}),
    allowMixedContent: false,
    adjustMarginsForEdgeToEdge: 'force',
  },
};

export default config;
