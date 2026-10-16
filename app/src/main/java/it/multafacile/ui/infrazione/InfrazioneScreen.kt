package it.multafacile.ui.infrazione

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import it.multafacile.R
import it.multafacile.rules.model.Infrazione
import it.multafacile.rules.model.TipoStrada
import it.multafacile.rules.model.TipoVeicolo
import it.multafacile.ui.components.DatePickerField
import it.multafacile.ui.components.DropdownField
import it.multafacile.ui.components.LabeledField
import it.multafacile.ui.components.Panel
import it.multafacile.ui.components.PrimaryButton

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun InfrazioneScreen(
    onBack: () -> Unit,
    onResult: (Long) -> Unit,
    viewModel: InfrazioneViewModel = hiltViewModel()
) {
    val state by viewModel.state.collectAsStateWithLifecycle()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.calcola_infrazione)) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = null)
                    }
                }
            )
        }
    ) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp)
                .verticalScroll(rememberScrollState()),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Panel(title = stringResource(R.string.dati_infrazione)) {
                DropdownField(
                    label = stringResource(R.string.infrazione),
                    options = Infrazione.entries,
                    selected = state.infrazione,
                    onSelected = viewModel::onInfrazione,
                    optionLabel = { "${it.codiceArticolo} - ${it.descrizione}" }
                )
                DropdownField(
                    label = stringResource(R.string.tipo_veicolo),
                    options = TipoVeicolo.entries,
                    selected = state.tipoVeicolo,
                    onSelected = viewModel::onTipoVeicolo,
                    optionLabel = { it.name }
                )
                DropdownField(
                    label = stringResource(R.string.tipo_strada),
                    options = TipoStrada.entries,
                    selected = state.tipoStrada,
                    onSelected = viewModel::onTipoStrada,
                    optionLabel = { it.name.replace('_', ' ') }
                )
                DatePickerField(
                    label = stringResource(R.string.data_verbale),
                    dateMillis = state.dataVerbale,
                    onDateSelected = viewModel::onDataVerbale
                )
                SwitchRow(stringResource(R.string.recidiva), state.recidiva, viewModel::onRecidiva)
            }
            Panel(title = stringResource(R.string.dati_conducente)) {
                LabeledField(
                    label = stringResource(R.string.punti_attuali),
                    value = state.puntiAttuali,
                    onValueChange = viewModel::onPunti,
                    keyboardType = KeyboardType.Number
                )
                SwitchRow(stringResource(R.string.neopatentato), state.neopatentato, viewModel::onNeopatentato)
            }
            PrimaryButton(
                text = stringResource(R.string.calcola),
                onClick = { viewModel.calcolaESalva(onResult) }
            )
        }
    }
}

@Composable
private fun SwitchRow(label: String, checked: Boolean, onChange: (Boolean) -> Unit) {
    Row(
        modifier = Modifier.fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Text(label)
        Switch(checked = checked, onCheckedChange = onChange)
    }
}
