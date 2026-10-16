package it.multafacile.ads

import android.app.Activity
import android.content.Context
import com.google.android.ump.ConsentInformation
import com.google.android.ump.ConsentRequestParameters
import com.google.android.ump.UserMessagingPlatform
import dagger.hilt.android.qualifiers.ApplicationContext
import it.multafacile.data.prefs.SettingsStore
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import java.util.concurrent.atomic.AtomicBoolean
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Google User Messaging Platform (UMP) consent flow, required for AdMob in the EEA/UK.
 * Ads are only requested once [ConsentInformation.canRequestAds] is true.
 */
@Singleton
class ConsentManager @Inject constructor(
    @ApplicationContext context: Context,
    private val settings: SettingsStore,
    private val adManager: AdManager
) {
    private val consentInformation: ConsentInformation =
        UserMessagingPlatform.getConsentInformation(context)
    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val adsInitialized = AtomicBoolean(false)

    val isPrivacyOptionsRequired: Boolean
        get() = consentInformation.privacyOptionsRequirementStatus ==
            ConsentInformation.PrivacyOptionsRequirementStatus.REQUIRED

    fun requestConsentIfNeeded(activity: Activity) {
        val params = ConsentRequestParameters.Builder()
            .setTagForUnderAgeOfConsent(false)
            .build()

        consentInformation.requestConsentInfoUpdate(
            activity,
            params,
            {
                UserMessagingPlatform.loadAndShowConsentFormIfRequired(activity) { _ ->
                    onConsentResolved(activity)
                }
            },
            { _ ->
                // Network or config failure: still try to serve ads if a prior consent allows it.
                onConsentResolved(activity)
            }
        )

        // Consent may already be available from a previous session.
        if (consentInformation.canRequestAds()) onConsentResolved(activity)
    }

    fun showPrivacyOptions(activity: Activity) {
        UserMessagingPlatform.showPrivacyOptionsForm(activity) { onConsentResolved(activity) }
    }

    private fun onConsentResolved(activity: Activity) {
        val canRequest = consentInformation.canRequestAds()
        scope.launch { settings.setAdsConsentGiven(canRequest) }
        if (canRequest && adsInitialized.compareAndSet(false, true)) {
            adManager.initialize(activity.applicationContext)
        }
    }
}
