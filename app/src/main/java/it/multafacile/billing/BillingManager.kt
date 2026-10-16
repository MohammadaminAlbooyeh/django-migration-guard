package it.multafacile.billing

import android.app.Activity
import android.content.Context
import com.android.billingclient.api.AcknowledgePurchaseParams
import com.android.billingclient.api.BillingClient
import com.android.billingclient.api.BillingClientStateListener
import com.android.billingclient.api.BillingFlowParams
import com.android.billingclient.api.BillingResult
import com.android.billingclient.api.PendingPurchasesParams
import com.android.billingclient.api.Purchase
import com.android.billingclient.api.PurchasesUpdatedListener
import com.android.billingclient.api.QueryProductDetailsParams
import com.android.billingclient.api.QueryPurchasesParams
import com.android.billingclient.api.acknowledgePurchase
import com.android.billingclient.api.queryProductDetails
import com.android.billingclient.api.queryPurchasesAsync
import dagger.hilt.android.qualifiers.ApplicationContext
import it.multafacile.data.prefs.SettingsStore
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableSharedFlow
import kotlinx.coroutines.flow.SharedFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.suspendCancellableCoroutine
import javax.inject.Inject
import javax.inject.Singleton
import kotlin.coroutines.resume

/**
 * Google Play Billing (v7) wrapper for the one-time "Pro" in-app product.
 * Entitlement is persisted in [SettingsStore] and re-verified on every connection.
 */
@Singleton
class BillingManager @Inject constructor(
    @ApplicationContext private val context: Context,
    private val settings: SettingsStore
) : PurchasesUpdatedListener {

    sealed interface Event {
        data object PurchaseCompleted : Event
        data object Restored : Event
        data object Unavailable : Event
    }

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)
    private val _events = MutableSharedFlow<Event>(extraBufferCapacity = 1)
    val events: SharedFlow<Event> = _events
    val isPro: Flow<Boolean> = settings.isPro

    private val client: BillingClient = BillingClient.newBuilder(context)
        .setListener(this)
        .enablePendingPurchases(
            PendingPurchasesParams.newBuilder().enableOneTimeProducts().build()
        )
        .build()

    init {
        scope.launch { if (connect()) syncPurchases() }
    }

    private suspend fun connect(): Boolean {
        if (client.isReady) return true
        return suspendCancellableCoroutine { cont ->
            client.startConnection(object : BillingClientStateListener {
                override fun onBillingSetupFinished(result: BillingResult) {
                    if (cont.isActive) cont.resume(result.responseCode == BillingClient.BillingResponseCode.OK)
                }
                override fun onBillingServiceDisconnected() {
                    if (cont.isActive) cont.resume(false)
                }
            })
        }
    }

    suspend fun launchPurchase(activity: Activity) {
        if (!connect()) { _events.tryEmit(Event.Unavailable); return }
        val params = QueryProductDetailsParams.newBuilder()
            .setProductList(
                listOf(
                    QueryProductDetailsParams.Product.newBuilder()
                        .setProductId(PRODUCT_ID_PRO)
                        .setProductType(BillingClient.ProductType.INAPP)
                        .build()
                )
            ).build()
        val result = client.queryProductDetails(params)
        val details = result.productDetailsList?.firstOrNull()
        if (result.billingResult.responseCode != BillingClient.BillingResponseCode.OK || details == null) {
            _events.tryEmit(Event.Unavailable); return
        }
        val flowParams = BillingFlowParams.newBuilder()
            .setProductDetailsParamsList(
                listOf(
                    BillingFlowParams.ProductDetailsParams.newBuilder()
                        .setProductDetails(details)
                        .build()
                )
            ).build()
        val launch = client.launchBillingFlow(activity, flowParams)
        if (launch.responseCode != BillingClient.BillingResponseCode.OK) _events.tryEmit(Event.Unavailable)
    }

    suspend fun restorePurchases() {
        if (!connect()) { _events.tryEmit(Event.Unavailable); return }
        syncPurchases()
        _events.tryEmit(Event.Restored)
    }

    override fun onPurchasesUpdated(result: BillingResult, purchases: List<Purchase>?) {
        if (result.responseCode == BillingClient.BillingResponseCode.OK && purchases != null) {
            scope.launch {
                val granted = handlePurchases(purchases)
                if (granted) _events.tryEmit(Event.PurchaseCompleted)
            }
        } else if (result.responseCode != BillingClient.BillingResponseCode.USER_CANCELED) {
            _events.tryEmit(Event.Unavailable)
        }
    }

    private suspend fun syncPurchases() {
        val params = QueryPurchasesParams.newBuilder()
            .setProductType(BillingClient.ProductType.INAPP).build()
        val result = client.queryPurchasesAsync(params)
        if (result.billingResult.responseCode == BillingClient.BillingResponseCode.OK) {
            val granted = handlePurchases(result.purchasesList)
            if (!granted) settings.setPro(false)
        }
    }

    /** Acknowledges new purchases and returns true if the Pro entitlement is active. */
    private suspend fun handlePurchases(purchases: List<Purchase>): Boolean {
        var pro = false
        for (p in purchases) {
            if (!p.products.contains(PRODUCT_ID_PRO)) continue
            if (p.purchaseState != Purchase.PurchaseState.PURCHASED) continue
            if (!p.isAcknowledged) {
                val ack = AcknowledgePurchaseParams.newBuilder()
                    .setPurchaseToken(p.purchaseToken).build()
                val r = client.acknowledgePurchase(ack)
                if (r.responseCode != BillingClient.BillingResponseCode.OK) continue
            }
            pro = true
        }
        if (pro) settings.setPro(true)
        return pro
    }

    companion object {
        const val PRODUCT_ID_PRO = "multafacile_pro"
    }
}
