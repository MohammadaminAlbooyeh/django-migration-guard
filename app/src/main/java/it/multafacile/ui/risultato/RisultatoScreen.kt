package it.multafacile.ui.risultato

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Share
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import kotlinx.coroutines.launch
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import dagger.hilt.android.lifecycle.HiltViewModel
import it.multafacile.R
import it.multafacile.data.db.MultaEntity
import it.multafacile.data.repository.MultaRepository
import it.multafacile.rules.model.MultaResult
import it.multafacile.ui.components.Panel
import it.multafacile.ui.components.PrimaryButton
import it.multafacile.ui.components.StatCard
import it.multafacile.util.formatDate
import it.multafacile.util.formatEuro
import it.multafacile.util.shareResult
import javax.inject.Inject

@HiltViewModel
class RisultatoViewModel @Inject constructor(
    private val repository: MultaRepository
) : ViewModel() {
    suspend fun load(id: Long): MultaEntity? = repository.getById(id)
    suspend fun segnaPagata(multa: MultaEntity) = repository.segnaComePagata(multa)
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun RisultatoScreen(
    multaId: Long,
    onBack: () -> Unit,
    viewModel: RisultatoViewModel = hiltViewModel()
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var multa by remember { mutableStateOf<MultaEntity?>(null) }

    LaunchedEffect(multaId) { multa = viewModel.load(multaId) }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.risultato)) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = null)
                    }
                },
                actions = {
                    multa?.let { m ->
                        IconButton(onClick = { context.shareResult(m.toResult()) }) {
                            Icon(Icons.Default.Share, contentDescription = stringResource(R.string.condividi))
                        }
                    }
                }
            )
        }
    ) { padding ->
        val m = multa ?: return@Scaffold
        Column(
            modifier = Modifier.fillMaxSize().padding(padding).padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp), modifier = Modifier.fillMaxWidth()) {
                StatCard(
                    label = stringResource(R.string.importo),
                    value = m.importoConMaggiorazioni.formatEuro(),
                    modifier = Modifier.weight(1f)
                )
                StatCard(
                    label = stringResource(R.string.punti_decurtati),
                    value = m.puntiDecurtati.toString(),
                    modifier = Modifier.weight(1f),
                    valueColor = MaterialTheme.colorScheme.error
                )
            }
            m.importoScontato?.let {
                StatCard(
                    label = stringResource(R.string.importo_scontato),
                    value = it.formatEuro(),
                    valueColor = MaterialTheme.colorScheme.secondary
                )
            }
            Panel(title = stringResource(R.string.dettagli)) {
                Text("${m.infrazioneCodice} ${m.note.orEmpty()}")
                Text("${stringResource(R.string.data_verbale)}: ${m.dataVerbale.formatDate()}")
                Text("${stringResource(R.string.scadenza)}: ${m.dataScadenzaPagamento.formatDate()}")
            }
            if (!m.pagata) {
                PrimaryButton(text = stringResource(R.string.segna_pagata), onClick = {
                    scope.launch {
                        viewModel.segnaPagata(m)
                        multa = m.copy(pagata = true)
                    }
                })
            }
        }
    }
}

private fun MultaEntity.toResult() = MultaResult(
    importoBase = importoBase,
    importoConMaggiorazioni = importoConMaggiorazioni,
    importoScontato = importoScontato,
    puntiDecurtati = puntiDecurtati,
    puntiResidui = 0,
    sospensionePatenteGiorni = null,
    dettagli = listOf("$infrazioneCodice ${note.orEmpty()}")
)
