NŪR AUDIO / OFFLINE FIX PACKAGE
Prepared: 30 November 2026
Source APK inspected: DOC-20261130-WA0009.apk
Package name found in the APK settings: com.we.muslim.by

FILES
1. nur.html
   Patched app page extracted from the uploaded APK. Use this as the local
   HTML entry page when rebuilding the APK from its original builder project.

2. WEBVIEW_FILE_PICKER_PATCH.kt
   Android Kotlin integration snippet for the native WebView file chooser.
   It must be merged into the WebChromeClient actually attached to the app's
   WebView. Preserve the existing permission, geolocation and window logic.

WHAT WAS CHANGED IN THE HTML
- Uses Al Quran Cloud's documented surah-audio CDN URL format for Alafasy.
- Retries a failed audio request once and adds a 60-second timeout.
- Checks HTTP status, response type and minimum downloaded file size.
- Reports useful failures such as network/TLS/CORS issues, timeouts, invalid
  responses and storage quota problems instead of hiding the error.
- Requests persistent browser storage where Android WebView supports it.
- Checks available browser storage before saving an audio file.
- Checks that a selected audio file is non-empty before ingesting it.
- Keeps the existing IndexedDB-based audio library. Downloaded/uploaded audio
  is saved within the app's WebView storage and should be available offline
  after the file has been saved successfully.
- Keeps the existing upload flow: the audio is saved locally before optional
  online Qur'an verse recognition/alignment is attempted.

NATIVE APK CHANGE STILL REQUIRED FOR FILE UPLOAD
The uploaded APK's compiled WebChromeClient classes did not contain an
onShowFileChooser override. Android's WebView default behavior cancels file
requests unless the host app handles this callback. The Kotlin snippet adds
that missing hand-off to Android's system picker.

IMPORTANT BUILD / SIGNING LIMITATION
This package is NOT a rebuilt or installable APK. The uploaded file is a
compiled APK, not the original Android/ APK-builder source project. The APK
also has an existing signing identity. Replacing files inside a compiled APK
invalidates its signature; a new signing key would not be accepted as a normal
update over the currently installed copy. The safe route is to import the
patched nur.html and Kotlin integration into the original APK Forge / Android
project, build it there, and sign it with the same original signing key.

PERMISSIONS / PRIVACY
- Internet access is required to download recitations and to use online verse
  recognition. Downloads cannot work with no network; offline playback works
  only after the audio has finished saving locally.
- The Android document picker provides a URI grant for the selected file; the
  app should not request broad all-files access merely to select an audio file.
- Audio saved in IndexedDB is local to this app installation/WebView profile.
  Clearing app data or uninstalling the app can remove those saved recordings.
- The app's existing optional QUD verse-recognition service is separate from
  local saving. The HTML retains its consent prompt before sending an uploaded
  recitation for online recognition.

TESTS PERFORMED
- Extracted and inspected the HTML, app settings, Android manifest and DEX
  classes in the uploaded APK.
- Confirmed the HTML already has an IndexedDB audio library and file input.
- Confirmed the APK's inspected WebChromeClient classes lack
  onShowFileChooser.
- Ran Node.js syntax checks on all executable inline JavaScript blocks in the
  patched HTML; the checks passed.
- Did not run the app on a physical Android device or build/sign an APK. The
  Android wrapper integration therefore still needs an Android build and
  device test.
