package it.multafacile.ads

import android.content.Context
import com.google.android.gms.ads.MobileAds
import it.multafacile.BuildConfig
import it.multafacile.data.prefs.SettingsStore
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.combine
import kotlinx.coroutines.launch
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class AdManager @Inject constructor(
    settings: SettingsStore
) {
    private val sdkReady = MutableStateFlow(false)

    /** True when the user is not Pro, consent allows ads and the Mobile Ads SDK is initialised. */
    val shouldShowAds: Flow<Boolean> =
        combine(settings.isPro, settings.adsConsentGiven, sdkReady) { isPro, consent, ready ->
            !isPro && consent && ready
        }

    fun initialize(context: Context) {
        CoroutineScope(Dispatchers.IO).launch {
            MobileAds.initialize(context) { sdkReady.value = true }
        }
    }

    companion object {
        val BANNER_AD_UNIT_ID: String = BuildConfig.ADMOB_BANNER_UNIT_ID
    }
}
