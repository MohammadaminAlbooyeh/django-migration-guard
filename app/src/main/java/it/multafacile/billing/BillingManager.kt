package it.multafacile.billing

import android.app.Activity
import it.multafacile.data.prefs.SettingsStore
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Thin wrapper around the Pro purchase flow. Google Play Billing is not yet wired in;
 * the Play Billing client should be plugged into [launchPurchase] when the library is added.
 */
@Singleton
class BillingManager @Inject constructor(
    private val settings: SettingsStore
) {
    val isPro: Flow<Boolean> = settings.isPro

    suspend fun launchPurchase(activity: Activity) {
        settings.setPro(true)
    }

    suspend fun restorePurchases() {
        // No-op until Play Billing is integrated.
    }

    companion object {
        const val PRODUCT_ID_PRO = "multafacile_pro"
    }
}
