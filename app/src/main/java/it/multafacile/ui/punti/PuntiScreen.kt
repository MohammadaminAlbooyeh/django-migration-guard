package it.multafacile.ui.punti

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import it.multafacile.R
import it.multafacile.ui.components.LabeledField
import it.multafacile.ui.components.Panel
import it.multafacile.ui.components.PrimaryButton
import it.multafacile.ui.components.StatCard

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun PuntiScreen(onBack: () -> Unit, viewModel: PuntiViewModel = hiltViewModel()) {
    val patente by viewModel.patente.collectAsStateWithLifecycle()
    var nome by remember { mutableStateOf("") }
    var numero by remember { mutableStateOf("") }
    var punti by remember { mutableStateOf("20") }
    var neopatentato by remember { mutableStateOf(false) }

    LaunchedEffect(patente) {
        patente?.let {
            nome = it.nome
            numero = it.numeroPatente
            punti = it.puntiAttuali.toString()
            neopatentato = it.neopatentato
        }
    }

    val puntiInt = punti.toIntOrNull() ?: 0
    val aRischio = viewModel.isARischio(puntiInt)

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.punti_patente)) },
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
            StatCard(
                label = stringResource(R.string.punti_attuali),
                value = puntiInt.toString(),
                valueColor = if (aRischio) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.primary
            )
            Panel(title = stringResource(R.string.dati_conducente)) {
                LabeledField(stringResource(R.string.nome), nome, { nome = it })
                LabeledField(stringResource(R.string.numero_patente), numero, { numero = it })
                LabeledField(
                    stringResource(R.string.punti_attuali), punti,
                    { punti = it.filter(Char::isDigit) }, keyboardType = KeyboardType.Number
                )
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Text(stringResource(R.string.neopatentato))
                    Switch(checked = neopatentato, onCheckedChange = { neopatentato = it })
                }
            }
            PrimaryButton(stringResource(R.string.salva), onClick = {
                viewModel.salva(nome, numero, puntiInt, neopatentato)
            })
        }
    }
}
