package it.multafacile.ui.velocita

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import it.multafacile.data.db.MultaEntity
import it.multafacile.data.prefs.SettingsStore
import it.multafacile.data.repository.MultaRepository
import it.multafacile.domain.CalcolaVelocitaUseCase
import it.multafacile.reminder.ReminderScheduler
import it.multafacile.rules.CdS2026
import it.multafacile.rules.model.Conducente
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

data class VelocitaUiState(
    val tipoStrada: TipoStrada = TipoStrada.URBANA,
    val tipoVeicolo: TipoVeicolo = TipoVeicolo.AUTOVETTURA,
    val limite: String = "50",
    val rilevata: String = "",
    val puntiAttuali: String = "20",
    val neopatentato: Boolean = false,
    val dataVerbale: Long = System.currentTimeMillis(),
    val errore: String? = null
) {
    val isValid: Boolean get() = limite.toIntOrNull() != null && rilevata.toIntOrNull() != null
}

@HiltViewModel
class VelocitaViewModel @Inject constructor(
    private val calcola: CalcolaVelocitaUseCase,
    private val repository: MultaRepository,
    private val scheduler: ReminderScheduler,
    private val settings: SettingsStore
) : ViewModel() {

    private val _state = MutableStateFlow(VelocitaUiState())
    val state: StateFlow<VelocitaUiState> = _state

    fun onTipoStrada(v: TipoStrada) = _state.update { it.copy(tipoStrada = v) }
    fun onTipoVeicolo(v: TipoVeicolo) = _state.update { it.copy(tipoVeicolo = v) }
    fun onLimite(v: String) = _state.update { it.copy(limite = v.filter(Char::isDigit)) }
    fun onRilevata(v: String) = _state.update { it.copy(rilevata = v.filter(Char::isDigit)) }
    fun onPunti(v: String) = _state.update { it.copy(puntiAttuali = v.filter(Char::isDigit)) }
    fun onNeopatentato(v: Boolean) = _state.update { it.copy(neopatentato = v) }
    fun onDataVerbale(v: Long) = _state.update { it.copy(dataVerbale = v) }

    fun calcolaESalva(onSaved: (Long) -> Unit) {
        val s = _state.value
        val limite = s.limite.toIntOrNull() ?: return
        val rilevata = s.rilevata.toIntOrNull() ?: return
        val punti = s.puntiAttuali.toIntOrNull() ?: CdS2026.PUNTI_PATENTE_INIZIALI

        viewModelScope.launch {
            val result = calcola(
                tipoStrada = s.tipoStrada,
                limite = limite,
                rilevata = rilevata,
                conducente = Conducente(puntiAttuali = punti, neopatentato = s.neopatentato),
                giorniDalVerbale = s.dataVerbale.giorniDaOggi()
            )
            val entity = MultaEntity(
                infrazioneCodice = "Art. 142",
                tipoVeicolo = s.tipoVeicolo.name,
                tipoStrada = s.tipoStrada.name,
                importoBase = result.importoBase,
                importoConMaggiorazioni = result.importoConMaggiorazioni,
                importoScontato = result.importoScontato,
                puntiDecurtati = result.puntiDecurtati,
                dataVerbale = s.dataVerbale,
                dataScadenzaPagamento = s.dataVerbale.plusGiorni(CdS2026.GIORNI_PAGAMENTO_ORDINARIO)
            )
            val id = repository.save(entity)
            if (settings.remindersEnabled.first()) {
                scheduler.schedule(entity.copy(id = id), settings.reminderDaysBefore.first())
            }
            onSaved(id)
        }
    }
}
