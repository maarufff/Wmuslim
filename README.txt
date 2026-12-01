W. MUSLIM — ANDROID PROJECT
===========================

PROJECT IMPORT
1. Extract every file and folder in this ZIP into the root of the GitHub repository.
2. Keep the hidden .github/workflows/build.yml file and all folder paths unchanged.
3. Commit and push the files to the main branch.
4. In GitHub, open Actions and run "Build Android APK" if it does not start automatically.
5. Download the android-apk artifact after the workflow completes successfully.

PACKAGE ID
The Capacitor app ID and builder package ID are aligned to com.we.muslim.by, the
package name recorded in this project's APK inspection notes.

SIGNING / INSTALLATION WARNING
The original APK's private signing key is NOT included in this ZIP. The workflow
creates a debug-signed APK using its own cached debug key. Matching the package
ID does not make that APK an update to an existing installation: Android also
requires the exact same signing certificate. Do not uninstall the currently
installed app or install over it until the original signing key is confirmed.
Uninstalling or clearing app data may remove Qur'an audio and other data stored
inside the app.

FILE UPLOAD SUPPORT
The project uses Capacitor 9. Its Android BridgeWebChromeClient implements
onShowFileChooser and opens Android's system picker for HTML file inputs. The
standalone Kotlin patch is retained as a reference only; it should not be
merged into the generated Capacitor wrapper.

OFFLINE AUDIO
The HTML keeps audio in IndexedDB/WebView storage. Audio must finish saving
while the device has network access before it can be played offline. Clearing
app data or uninstalling may erase that storage. External APIs/CDNs still need
network access.

BUILD SCOPE
The workflow produces a debug APK for testing/personal distribution, not a
Play Store release. This ZIP is source project material, not a built APK.
