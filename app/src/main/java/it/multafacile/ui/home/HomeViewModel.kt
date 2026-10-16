package it.multafacile.ui.home

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import it.multafacile.ads.AdManager
import it.multafacile.data.repository.MultaRepository
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.stateIn
import javax.inject.Inject

@HiltViewModel
class HomeViewModel @Inject constructor(
    repository: MultaRepository,
    adManager: AdManager
) : ViewModel() {

    val multePendenti: StateFlow<Int> = repository.observePendenti()
        .map { it.size }
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), 0)

    val showAds: StateFlow<Boolean> = adManager.shouldShowAds
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), false)
}
