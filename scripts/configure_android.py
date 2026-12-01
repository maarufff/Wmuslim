#!/usr/bin/env python3
import json, re, pathlib, xml.etree.ElementTree as ET, shutil
ROOT = pathlib.Path(__file__).resolve().parents[1]
S = json.loads((ROOT / 'builder-settings.json').read_text(encoding='utf-8'))
ANDROID = '{http://schemas.android.com/apk/res/android}'
ET.register_namespace('android', 'http://schemas.android.com/apk/res/android')
manifest = ROOT / 'android/app/src/main/AndroidManifest.xml'
tree = ET.parse(manifest); root = tree.getroot()
permissions = []
if S['permissions'].get('camera'): permissions.append('android.permission.CAMERA')
if S['permissions'].get('microphone'): permissions.extend(['android.permission.RECORD_AUDIO','android.permission.MODIFY_AUDIO_SETTINGS'])
if S['permissions'].get('location'): permissions.extend(['android.permission.ACCESS_COARSE_LOCATION','android.permission.ACCESS_FINE_LOCATION'])
if S['permissions'].get('notifications'): permissions.append('android.permission.POST_NOTIFICATIONS')
if S['permissions'].get('vibration'): permissions.append('android.permission.VIBRATE')
existing = {e.get(ANDROID+'name') for e in root.findall('uses-permission')}
for name in permissions:
    if name not in existing:
        ET.SubElement(root, 'uses-permission', {ANDROID+'name': name})
if S['orientation'] != 'unspecified':
    for activity in root.findall('.//activity'):
        if activity.get(ANDROID+'name','').endswith('MainActivity') or activity.get(ANDROID+'name') == '.MainActivity':
            activity.set(ANDROID+'screenOrientation', S['orientation'])
            break
tree.write(manifest, encoding='utf-8', xml_declaration=True)
# App display name
strings = ROOT / 'android/app/src/main/res/values/strings.xml'
if strings.exists():
    st = ET.parse(strings); sr = st.getroot()
    for el in sr.findall('string'):
        if el.get('name') == 'app_name': el.text = S['appName']
    st.write(strings, encoding='utf-8', xml_declaration=True)
# App version: support Gradle Groovy and Kotlin files
for gradle in [ROOT/'android/app/build.gradle', ROOT/'android/app/build.gradle.kts']:
    if gradle.exists():
        text = gradle.read_text(encoding='utf-8')
        text, n1 = re.subn(r'(?m)^([ 	]*versionCode[ 	]*=?[ 	]*)[0-9]+', lambda m: m.group(1)+str(S['versionCode']), text, count=1)
        text, n2 = re.subn(r"""(?m)^([ 	]*versionName[ 	]*=?[ 	]*)["'][^"']+["']""", lambda m: m.group(1)+'"'+S['versionName']+'"', text, count=1)
        if n1 == 0 or n2 == 0:
            raise SystemExit('Could not safely set Android versionCode/versionName in '+str(gradle))
        gradle.write_text(text, encoding='utf-8')
# Replace the generated starter activity with the selected native window settings
package = S['packageId']
java_dir = ROOT / 'android/app/src/main/java' / pathlib.Path(*package.split('.'))
java_dir.mkdir(parents=True, exist_ok=True)
flags = []
if S['secureScreen']: flags.append('    getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);')
if S['keepAwake']: flags.append('    getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);')
if S['displayMode'] in ('fullscreen','immersive'): flags.append('    getWindow().setFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN, WindowManager.LayoutParams.FLAG_FULLSCREEN);')
base_ui = []
if S['displayMode'] == 'immersive':
    base_ui = ['View.SYSTEM_UI_FLAG_LAYOUT_STABLE','View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION','View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN','View.SYSTEM_UI_FLAG_HIDE_NAVIGATION','View.SYSTEM_UI_FLAG_FULLSCREEN','View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY']
color = S['theme']
java = [
    'package '+package+';',
    'import android.os.Bundle;',
    'import android.graphics.Color;',
    'import android.view.View;',
    'import android.view.WindowManager;',
    'import com.getcapacitor.BridgeActivity;',
    'public class MainActivity extends BridgeActivity {',
    '  @Override public void onCreate(Bundle savedInstanceState) {',
    '    super.onCreate(savedInstanceState);',
    '    getWindow().setStatusBarColor(Color.parseColor("'+color+'"));',
    '    getWindow().setNavigationBarColor(Color.parseColor("'+color+'"));',
]
java += flags
if base_ui:
    java.append('    applyImmersiveMode();')
java += [
    '  }',
]
if base_ui:
    java += [
        '  private void applyImmersiveMode() {',
        '    getWindow().getDecorView().setSystemUiVisibility('+' | '.join(base_ui)+');',
        '  }',
        '  @Override public void onWindowFocusChanged(boolean hasFocus) {',
        '    super.onWindowFocusChanged(hasFocus);',
        '    if (hasFocus) applyImmersiveMode();',
        '  }',
    ]
java.append('}')
(java_dir/'MainActivity.java').write_text('\n'.join(java)+'\n', encoding='utf-8')
# Install the generated launcher icon files in the Android resource folders
for density, folder in [('mdpi','mipmap-mdpi'),('hdpi','mipmap-hdpi'),('xhdpi','mipmap-xhdpi'),('xxhdpi','mipmap-xxhdpi'),('xxxhdpi','mipmap-xxxhdpi')]:
    src = ROOT/'icons'/ (density+'.png')
    round_src = ROOT/'icons'/ (density+'-round.png')
    dest = ROOT/'android/app/src/main/res'/folder
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest/'ic_launcher.png')
    shutil.copyfile(round_src, dest/'ic_launcher_round.png')
# Use the generated legacy icons rather than the template adaptive placeholder
adaptive = ROOT/'android/app/src/main/res/mipmap-anydpi-v26'
if adaptive.exists(): shutil.rmtree(adaptive)
