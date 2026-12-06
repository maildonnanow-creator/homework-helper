import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'au.com.homeworkhelper.app',
  appName: 'Homework Helper',
  webDir: 'static',
  bundledWebRuntime: false,
  server: {
    androidScheme: 'https'
  }
};

export default config;
