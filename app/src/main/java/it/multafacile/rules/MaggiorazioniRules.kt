package it.multafacile.rules

object MaggiorazioniRules {

    fun applicaMaggiorazioneRitardo(importoBase: Double, giorniRitardo: Int): Double {
        if (giorniRitardo <= CdS2026.GIORNI_PAGAMENTO_ORDINARIO) return importoBase
        return importoBase * (1 + CdS2026.MAGGIORAZIONE_RITARDO_PERCENTUALE)
    }

    fun applicaRecidiva(importo: Double, recidiva: Boolean): Double =
        if (recidiva) importo * 1.2 else importo
}
