package it.multafacile.ui.pro

import android.app.Activity
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import it.multafacile.R
import it.multafacile.billing.BillingManager
import it.multafacile.ui.components.Panel
import it.multafacile.ui.components.PrimaryButton
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class ProViewModel @Inject constructor(
    private val billing: BillingManager
) : ViewModel() {
    val isPro = billing.isPro.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), false)

    fun acquista(activity: Activity) = viewModelScope.launch { billing.launchPurchase(activity) }
    fun ripristina() = viewModelScope.launch { billing.restorePurchases() }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ProScreen(onBack: () -> Unit, viewModel: ProViewModel = hiltViewModel()) {
    val isPro by viewModel.isPro.collectAsStateWithLifecycle()
    val context = LocalContext.current

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.passa_a_pro)) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = null)
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier.fillMaxSize().padding(padding).padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Panel(title = stringResource(R.string.vantaggi_pro)) {
                Text(stringResource(R.string.pro_no_ads))
                Text(stringResource(R.string.pro_storico_illimitato))
                Text(stringResource(R.string.pro_supporto))
            }
            if (isPro) {
                Text(stringResource(R.string.sei_gia_pro))
            } else {
                PrimaryButton(stringResource(R.string.acquista_pro), onClick = {
                    (context as? Activity)?.let(viewModel::acquista)
                })
                PrimaryButton(stringResource(R.string.ripristina_acquisti), onClick = viewModel::ripristina)
            }
        }
    }
}
