package it.multafacile.domain

import it.multafacile.rules.PuntiRules
import it.multafacile.rules.ScontoRules
import it.multafacile.rules.VelocitaRules
import it.multafacile.rules.model.Conducente
import it.multafacile.rules.model.MultaResult
import it.multafacile.rules.model.TipoStrada
import javax.inject.Inject

class CalcolaVelocitaUseCase @Inject constructor() {

    operator fun invoke(
        tipoStrada: TipoStrada,
        limite: Int,
        rilevata: Int,
        conducente: Conducente,
        giorniDalVerbale: Int = 0
    ): MultaResult {
        val esito = VelocitaRules.valuta(tipoStrada, limite, rilevata)
        val importoBase = (esito.importoMinimo + esito.importoMassimo) / 2
        val importoScontato = ScontoRules.calcolaImportoScontato(importoBase, giorniDalVerbale)
        val puntiResidui = PuntiRules.calcolaPuntiResidui(
            conducente.puntiAttuali,
            esito.puntiDecurtati,
            conducente.neopatentato
        )

        return MultaResult(
            importoBase = importoBase,
            importoConMaggiorazioni = importoBase,
            importoScontato = importoScontato,
            puntiDecurtati = esito.puntiDecurtati,
            puntiResidui = puntiResidui,
            sospensionePatenteGiorni = esito.sospensionePatenteGiorni,
            dettagli = listOf("Eccesso di velocita: ${esito.eccessoKmh} km/h")
        )
    }
}
