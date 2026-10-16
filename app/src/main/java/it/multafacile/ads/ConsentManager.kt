package it.multafacile.ads

import android.app.Activity
import it.multafacile.data.prefs.SettingsStore
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Placeholder for the Google UMP consent flow. Replace the body of
 * [requestConsentIfNeeded] with the UMP SDK once the dependency is added.
 */
@Singleton
class ConsentManager @Inject constructor(
    private val settings: SettingsStore
) {
    fun requestConsentIfNeeded(activity: Activity) {
        CoroutineScope(Dispatchers.IO).launch {
            settings.setAdsConsentGiven(true)
        }
    }
}
