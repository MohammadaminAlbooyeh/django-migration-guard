package it.multafacile.domain

import it.multafacile.rules.PuntiRules
import javax.inject.Inject

class CalcolaPuntiUseCase @Inject constructor() {

    operator fun invoke(puntiAttuali: Int, puntiDecurtati: Int, neopatentato: Boolean): Int =
        PuntiRules.calcolaPuntiResidui(puntiAttuali, puntiDecurtati, neopatentato)

    fun isARischio(puntiResidui: Int): Boolean = PuntiRules.isPatenteARischio(puntiResidui)

    fun isRevocata(puntiResidui: Int): Boolean = PuntiRules.isPatenteRevocata(puntiResidui)
}
