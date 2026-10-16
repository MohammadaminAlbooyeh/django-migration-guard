package it.multafacile.domain

import it.multafacile.rules.MaggiorazioniRules
import it.multafacile.rules.PuntiRules
import it.multafacile.rules.ScontoRules
import it.multafacile.rules.model.Conducente
import it.multafacile.rules.model.Infrazione
import it.multafacile.rules.model.MultaResult
import javax.inject.Inject

class CalcolaInfrazioneUseCase @Inject constructor() {

    operator fun invoke(
        infrazione: Infrazione,
        conducente: Conducente,
        recidiva: Boolean = false,
        giorniRitardo: Int = 0,
        giorniDalVerbale: Int = 0
    ): MultaResult {
        val importoBase = (infrazione.importoMinimo + infrazione.importoMassimo) / 2
        val importoConRecidiva = MaggiorazioniRules.applicaRecidiva(importoBase, recidiva)
        val importoConMaggiorazioni = MaggiorazioniRules.applicaMaggiorazioneRitardo(importoConRecidiva, giorniRitardo)
        val importoScontato = ScontoRules.calcolaImportoScontato(importoBase, giorniDalVerbale)
        val puntiResidui = PuntiRules.calcolaPuntiResidui(
            conducente.puntiAttuali,
            infrazione.puntiDecurtati,
            conducente.neopatentato
        )

        return MultaResult(
            importoBase = importoBase,
            importoConMaggiorazioni = importoConMaggiorazioni,
            importoScontato = importoScontato,
            puntiDecurtati = infrazione.puntiDecurtati,
            puntiResidui = puntiResidui,
            sospensionePatenteGiorni = infrazione.sospensionePatenteGiorni,
            dettagli = listOf("${infrazione.codiceArticolo}: ${infrazione.descrizione}")
        )
    }
}
