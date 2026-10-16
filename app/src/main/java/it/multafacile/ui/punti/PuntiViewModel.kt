package it.multafacile.ui.punti

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import it.multafacile.data.db.PatenteDao
import it.multafacile.data.db.PatenteEntity
import it.multafacile.domain.CalcolaPuntiUseCase
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.launch
import javax.inject.Inject

@HiltViewModel
class PuntiViewModel @Inject constructor(
    private val patenteDao: PatenteDao,
    private val calcolaPunti: CalcolaPuntiUseCase
) : ViewModel() {

    val patente: StateFlow<PatenteEntity?> = patenteDao.observeCurrent()
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)

    fun salva(nome: String, numero: String, punti: Int, neopatentato: Boolean) {
        viewModelScope.launch {
            val current = patente.value
            val entity = PatenteEntity(
                id = current?.id ?: 0,
                nome = nome,
                numeroPatente = numero,
                puntiAttuali = punti,
                neopatentato = neopatentato,
                dataConseguimento = current?.dataConseguimento
            )
            patenteDao.insert(entity)
        }
    }

    fun isARischio(punti: Int) = calcolaPunti.isARischio(punti)
}
