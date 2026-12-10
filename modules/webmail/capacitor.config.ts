import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.scopemail.mail',
  appName: 'ScopeMail',
  webDir: 'dist',
  backgroundColor: '#2F6FED',
  android: {
    allowMixedContent: false,
  },
  server: {
    androidScheme: 'http',
  },
  plugins: {
    SplashScreen: {
      launchShowDuration: 0,
      backgroundColor: '#2F6FED',
      showSpinner: false,
      androidSplashInAnimation: 'fade_in',
      androidSplashOutAnimation: 'fade_out',
    },
    StatusBar: {
      style: 'DARK',
      overlay: false,
    },
    PushNotifications: {
      presentationOptions: ['badge', 'sound', 'alert'],
    },
  },
};

export default config;