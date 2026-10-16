package it.multafacile.ui.storico

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material3.Card
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import it.multafacile.R
import it.multafacile.data.db.MultaEntity
import it.multafacile.data.repository.MultaRepository
import it.multafacile.reminder.ReminderScheduler
import it.multafacile.util.formatDate
import it.multafacile.util.formatEuro
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class StoricoViewModel @Inject constructor(
    private val repository: MultaRepository,
    private val scheduler: ReminderScheduler
) : ViewModel() {
    val multe: StateFlow<List<MultaEntity>> = repository.observeAll()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    fun elimina(multa: MultaEntity) {
        viewModelScope.launch {
            scheduler.cancel(multa)
            repository.delete(multa)
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun StoricoScreen(
    onBack: () -> Unit,
    onOpen: (Long) -> Unit,
    viewModel: StoricoViewModel = hiltViewModel()
) {
    val multe by viewModel.multe.collectAsStateWithLifecycle()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.storico)) },
                navigationIcon = {
                    IconButton(onClick = onBack) {
                        Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = null)
                    }
                }
            )
        }
    ) { padding ->
        LazyColumn(
            modifier = Modifier.fillMaxSize().padding(padding),
            contentPadding = androidx.compose.foundation.layout.PaddingValues(16.dp),
            verticalArrangement = Arrangement.spacedBy(8.dp)
        ) {
            items(multe, key = { it.id }) { multa ->
                Card(modifier = Modifier.fillMaxWidth().clickable { onOpen(multa.id) }) {
                    Row(
                        modifier = Modifier.padding(16.dp).fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        Column(modifier = Modifier.weight(1f)) {
                            Text(multa.infrazioneCodice, style = MaterialTheme.typography.titleMedium)
                            Text(multa.dataVerbale.formatDate())
                            Text(
                                multa.importoConMaggiorazioni.formatEuro(),
                                color = if (multa.pagata) MaterialTheme.colorScheme.secondary else MaterialTheme.colorScheme.error
                            )
                        }
                        IconButton(onClick = { viewModel.elimina(multa) }) {
                            Icon(Icons.Default.Delete, contentDescription = stringResource(R.string.elimina))
                        }
                    }
                }
            }
        }
    }
}
