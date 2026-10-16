package it.multafacile.rules

object PuntiRules {

    fun calcolaPuntiResidui(puntiAttuali: Int, puntiDecurtati: Int, neopatentato: Boolean): Int {
        val decurtazioneEffettiva = if (neopatentato) (puntiDecurtati * 1.5).toInt() else puntiDecurtati
        return (puntiAttuali - decurtazioneEffettiva).coerceAtLeast(0)
    }

    fun isPatenteARischio(puntiResidui: Int): Boolean = puntiResidui <= 5

    fun isPatenteRevocata(puntiResidui: Int): Boolean = puntiResidui <= 0
}
