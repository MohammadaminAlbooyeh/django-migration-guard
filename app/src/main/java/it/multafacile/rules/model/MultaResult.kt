package it.multafacile.rules.model

data class MultaResult(
    val importoBase: Double,
    val importoConMaggiorazioni: Double,
    val importoScontato: Double?,
    val puntiDecurtati: Int,
    val puntiResidui: Int,
    val sospensionePatenteGiorni: IntRange?,
    val dettagli: List<String> = emptyList()
)
