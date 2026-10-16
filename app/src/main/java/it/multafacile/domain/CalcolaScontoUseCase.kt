package it.multafacile.domain

import it.multafacile.rules.ScontoRules
import javax.inject.Inject

class CalcolaScontoUseCase @Inject constructor() {

    operator fun invoke(importoBase: Double, giorniDalVerbale: Int): Double? =
        ScontoRules.calcolaImportoScontato(importoBase, giorniDalVerbale)
}
