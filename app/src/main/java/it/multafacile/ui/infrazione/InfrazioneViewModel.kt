package it.multafacile.ui.infrazione

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import it.multafacile.data.db.MultaEntity
import it.multafacile.data.prefs.SettingsStore
import it.multafacile.data.repository.MultaRepository
import it.multafacile.domain.CalcolaInfrazioneUseCase
import it.multafacile.reminder.ReminderScheduler
import it.multafacile.rules.CdS2026
import it.multafacile.rules.model.Conducente
import it.multafacile.rules.model.Infrazione
import it.multafacile.rules.model.TipoStrada
import it.multafacile.rules.model.TipoVeicolo
import it.multafacile.util.giorniDaOggi
import it.multafacile.util.plusGiorni
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import javax.inject.Inject

data class InfrazioneUiState(
    val infrazione: Infrazione = Infrazione.SOSTA_VIETATA,
    val tipoVeicolo: TipoVeicolo = TipoVeicolo.AUTOVETTURA,
    val tipoStrada: TipoStrada = TipoStrada.URBANA,
    val puntiAttuali: String = "20",
    val neopatentato: Boolean = false,
    val recidiva: Boolean = false,
    val dataVerbale: Long = System.currentTimeMillis()
)

@HiltViewModel
class InfrazioneViewModel @Inject constructor(
    private val calcola: CalcolaInfrazioneUseCase,
    private val repository: MultaRepository,
    private val scheduler: ReminderScheduler,
    private val settings: SettingsStore
) : ViewModel() {

    private val _state = MutableStateFlow(InfrazioneUiState())
    val state: StateFlow<InfrazioneUiState> = _state

    fun onInfrazione(v: Infrazione) = _state.update { it.copy(infrazione = v) }
    fun onTipoVeicolo(v: TipoVeicolo) = _state.update { it.copy(tipoVeicolo = v) }
    fun onTipoStrada(v: TipoStrada) = _state.update { it.copy(tipoStrada = v) }
    fun onPunti(v: String) = _state.update { it.copy(puntiAttuali = v.filter(Char::isDigit)) }
    fun onNeopatentato(v: Boolean) = _state.update { it.copy(neopatentato = v) }
    fun onRecidiva(v: Boolean) = _state.update { it.copy(recidiva = v) }
    fun onDataVerbale(v: Long) = _state.update { it.copy(dataVerbale = v) }

    fun calcolaESalva(onSaved: (Long) -> Unit) {
        val s = _state.value
        val punti = s.puntiAttuali.toIntOrNull() ?: CdS2026.PUNTI_PATENTE_INIZIALI
        viewModelScope.launch {
            val giorni = s.dataVerbale.giorniDaOggi()
            val result = calcola(
                infrazione = s.infrazione,
                conducente = Conducente(puntiAttuali = punti, neopatentato = s.neopatentato),
                recidiva = s.recidiva,
                giorniRitardo = giorni,
                giorniDalVerbale = giorni
            )
            val entity = MultaEntity(
                infrazioneCodice = s.infrazione.codiceArticolo,
                tipoVeicolo = s.tipoVeicolo.name,
                tipoStrada = s.tipoStrada.name,
                importoBase = result.importoBase,
                importoConMaggiorazioni = result.importoConMaggiorazioni,
                importoScontato = result.importoScontato,
                puntiDecurtati = result.puntiDecurtati,
                dataVerbale = s.dataVerbale,
                dataScadenzaPagamento = s.dataVerbale.plusGiorni(CdS2026.GIORNI_PAGAMENTO_ORDINARIO),
                note = s.infrazione.descrizione
            )
            val id = repository.save(entity)
            if (settings.remindersEnabled.first()) {
                scheduler.schedule(entity.copy(id = id), settings.reminderDaysBefore.first())
            }
            onSaved(id)
        }
    }
}
