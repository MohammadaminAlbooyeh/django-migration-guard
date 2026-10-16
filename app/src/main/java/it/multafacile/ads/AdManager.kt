package it.multafacile.ads

import it.multafacile.data.prefs.SettingsStore
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.combine
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class AdManager @Inject constructor(
    settings: SettingsStore
) {
    val shouldShowAds: Flow<Boolean> =
        combine(settings.isPro, settings.adsConsentGiven) { isPro, consent -> !isPro && consent }

    companion object {
        const val BANNER_AD_UNIT_ID = "ca-app-pub-3940256099942544/6300978111"
    }
}
