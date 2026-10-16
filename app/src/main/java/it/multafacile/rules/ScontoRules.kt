package it.multafacile.rules

object ScontoRules {

    fun calcolaImportoScontato(importoBase: Double, giorniDalVerbale: Int): Double? {
        if (giorniDalVerbale > CdS2026.GIORNI_PAGAMENTO_RAPIDO) return null
        return importoBase * (1 - CdS2026.SCONTO_PAGAMENTO_RAPIDO_PERCENTUALE)
    }

    fun isEntroTermineRapido(giorniDalVerbale: Int): Boolean =
        giorniDalVerbale <= CdS2026.GIORNI_PAGAMENTO_RAPIDO
}
