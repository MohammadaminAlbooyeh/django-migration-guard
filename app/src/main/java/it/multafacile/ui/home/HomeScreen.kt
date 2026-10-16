package it.multafacile.ui.home

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Settings
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import it.multafacile.R
import it.multafacile.ui.components.BannerAd
import it.multafacile.ui.components.PrimaryButton
import it.multafacile.ui.components.StatCard

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HomeScreen(
    onVelocita: () -> Unit,
    onInfrazione: () -> Unit,
    onPunti: () -> Unit,
    onStorico: () -> Unit,
    onSettings: () -> Unit,
    onPro: () -> Unit,
    viewModel: HomeViewModel = hiltViewModel()
) {
    val pendenti by viewModel.multePendenti.collectAsStateWithLifecycle()
    val showAds by viewModel.showAds.collectAsStateWithLifecycle()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.app_name)) },
                actions = {
                    IconButton(onClick = onSettings) {
                        Icon(Icons.Default.Settings, contentDescription = stringResource(R.string.settings))
                    }
                }
            )
        },
        bottomBar = { BannerAd(visible = showAds) }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp)
                .verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            StatCard(label = stringResource(R.string.multe_pendenti), value = pendenti.toString())
            PrimaryButton(text = stringResource(R.string.calcola_velocita), onClick = onVelocita)
            PrimaryButton(text = stringResource(R.string.calcola_infrazione), onClick = onInfrazione)
            OutlinedButton(onClick = onPunti, modifier = Modifier.fillMaxWidth()) {
                Text(stringResource(R.string.punti_patente))
            }
            OutlinedButton(onClick = onStorico, modifier = Modifier.fillMaxWidth()) {
                Text(stringResource(R.string.storico))
            }
            if (showAds) {
                OutlinedButton(onClick = onPro, modifier = Modifier.fillMaxWidth()) {
                    Text(stringResource(R.string.passa_a_pro))
                }
            }
        }
    }
}
