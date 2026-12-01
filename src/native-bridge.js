import { Capacitor } from '@capacitor/core';
import { Share } from '@capacitor/share';
import { Haptics } from '@capacitor/haptics';
import { Geolocation } from '@capacitor/geolocation';
import { Camera } from '@capacitor/camera';
import { Network } from '@capacitor/network';
import { Clipboard } from '@capacitor/clipboard';
import { Device } from '@capacitor/device';
import { Toast } from '@capacitor/toast';
import { Preferences } from '@capacitor/preferences';
import { Filesystem, Directory, Encoding } from '@capacitor/filesystem';
import { Browser } from '@capacitor/browser';
import { LocalNotifications } from '@capacitor/local-notifications';
import { App } from '@capacitor/app';
const api = {
  isNative: () => Capacitor.isNativePlatform(),
  share: options => Share.share(options || {}),
  vibrate: duration => Haptics.vibrate({ duration: Number(duration) || 250 }),
  getCurrentPosition: options => Geolocation.getCurrentPosition(options || {}),
  choosePhoto: options => Camera.getPhoto(Object.assign({ quality: 85, resultType: 'dataUrl', source: 'PROMPT' }, options || {})),
  getNetworkStatus: () => Network.getStatus(),
  onNetworkChange: callback => Network.addListener('networkStatusChange', callback),
  copyText: text => Clipboard.write({ string: String(text ?? '') }),
  readClipboard: () => Clipboard.read(),
  getDeviceInfo: () => Device.getInfo(),
  showToast: text => Toast.show({ text: String(text ?? '') }),
  saveSetting: (key, value) => Preferences.set({ key: String(key), value: String(value) }),
  readSetting: key => Preferences.get({ key: String(key) }),
  removeSetting: key => Preferences.remove({ key: String(key) }),
  writeTextFile: (path, data, directory = Directory.Documents) => Filesystem.writeFile({ path, data: String(data), directory, encoding: Encoding.UTF8 }),
  readTextFile: (path, directory = Directory.Documents) => Filesystem.readFile({ path, directory, encoding: Encoding.UTF8 }),
  openBrowser: url => Browser.open({ url: String(url) }),
  requestNotificationPermission: () => LocalNotifications.requestPermissions(),
  scheduleNotification: async options => {
    const permission = await LocalNotifications.requestPermissions();
    if (permission.display !== 'granted') throw new Error('Notification permission was not granted.');
    const when = options && options.at ? new Date(options.at) : new Date(Date.now() + 5000);
    return LocalNotifications.schedule({ notifications: [{ id: Number(options && options.id) || 1, title: String(options && options.title || 'Reminder'), body: String(options && options.body || ''), schedule: { at: when } }] });
  },
  addBackButtonListener: callback => App.addListener('backButton', callback),
  exitApp: () => App.exitApp()
};
window.AppNative = Object.freeze(api);
window.dispatchEvent(new Event("appnative-ready"));
