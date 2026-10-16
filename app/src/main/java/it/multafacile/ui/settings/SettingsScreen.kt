package it.multafacile.ui.settings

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
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Slider
import androidx.compose.material3.Switch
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
import it.multafacile.data.prefs.SettingsStore
import it.multafacile.ui.components.DropdownField
import it.multafacile.ui.components.Panel
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class SettingsViewModel @Inject constructor(
    private val settings: SettingsStore
) : ViewModel() {
    val remindersEnabled = settings.remindersEnabled.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), true)
    val reminderDays = settings.reminderDaysBefore.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), 3)
    val language = settings.language.stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), "it")

    fun setReminders(v: Boolean) = viewModelScope.launch { settings.setRemindersEnabled(v) }
    fun setReminderDays(v: Int) = viewModelScope.launch { settings.setReminderDaysBefore(v) }
    fun setLanguage(v: String) = viewModelScope.launch { settings.setLanguage(v) }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun SettingsScreen(onBack: () -> Unit, viewModel: SettingsViewModel = hiltViewModel()) {
    val reminders by viewModel.remindersEnabled.collectAsStateWithLifecycle()
    val days by viewModel.reminderDays.collectAsStateWithLifecycle()
    val language by viewModel.language.collectAsStateWithLifecycle()

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text(stringResource(R.string.settings)) },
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
            Panel(title = stringResource(R.string.promemoria)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Text(stringResource(R.string.abilita_promemoria))
                    Switch(checked = reminders, onCheckedChange = viewModel::setReminders)
                }
                Text(stringResource(R.string.giorni_prima_scadenza, days))
                Slider(
                    value = days.toFloat(),
                    onValueChange = { viewModel.setReminderDays(it.toInt()) },
                    valueRange = 1f..14f,
                    steps = 12,
                    enabled = reminders
                )
            }
            Panel(title = stringResource(R.string.lingua)) {
                DropdownField(
                    label = stringResource(R.string.lingua),
                    options = listOf("it", "en", "fa"),
                    selected = language,
                    onSelected = viewModel::setLanguage,
                    optionLabel = {
                        when (it) {
                            "it" -> "Italiano"
                            "en" -> "English"
                            else -> "فارسی"
                        }
                    }
                )
            }
        }
    }
}
