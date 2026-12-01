/*
 * Nūr APK — Android WebView audio file-picker integration
 *
 * Add the imports below to the Activity that owns the WebView.
 * The Activity must extend ComponentActivity/AppCompatActivity (the AndroidX
 * Activity Result API owner). Keep the WebChromeClient already installed by
 * the APK and merge the override below into THAT client; do not replace the
 * existing client or remove its permission/geolocation/window callbacks.
 */

import android.app.Activity
import android.net.Uri
import android.webkit.ValueCallback
import android.webkit.WebChromeClient
import android.webkit.WebView
import androidx.activity.result.contract.ActivityResultContracts

// Place these properties inside the Activity that owns the WebView.
private var pendingWebFileCallback: ValueCallback<Array<Uri>>? = null

private val webAudioFilePicker = registerForActivityResult(
    ActivityResultContracts.StartActivityForResult()
) { result ->
    val callback = pendingWebFileCallback
    pendingWebFileCallback = null

    val selectedFiles = if (
        result.resultCode == Activity.RESULT_OK && result.data != null
    ) {
        WebChromeClient.FileChooserParams.parseResult(
            result.resultCode,
            result.data
        )
    } else {
        null
    }

    callback?.onReceiveValue(selectedFiles)
}

/*
 * Add this override to the WebChromeClient instance actually assigned to
 * webView.webChromeClient. It supports the file types and single/multiple
 * selection requested by the page's <input type="file"> element.
 */
override fun onShowFileChooser(
    webView: WebView,
    filePathCallback: ValueCallback<Array<Uri>>,
    fileChooserParams: WebChromeClient.FileChooserParams
): Boolean {
    // A second chooser request supersedes any unresolved previous request.
    pendingWebFileCallback?.onReceiveValue(null)
    pendingWebFileCallback = filePathCallback

    return try {
        // Android builds the picker Intent from the page's accept/multiple
        // attributes. This avoids broad legacy storage permissions.
        webAudioFilePicker.launch(fileChooserParams.createIntent())
        true
    } catch (error: Exception) {
        pendingWebFileCallback?.onReceiveValue(null)
        pendingWebFileCallback = null
        true // The callback has been completed with null (cancel/failure).
    }
}

/*
 * In the Activity's onDestroy(), before super.onDestroy(), clear any pending
 * WebView callback:
 *
 * pendingWebFileCallback?.onReceiveValue(null)
 * pendingWebFileCallback = null
 *
 * If the current MainActivity is a plain android.app.Activity rather than a
 * ComponentActivity/AppCompatActivity, use the legacy startActivityForResult
 * flow instead; registerForActivityResult is not available on plain Activity.
 */
