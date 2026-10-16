package it.multafacile.rules.model

data class MultaInput(
    val infrazione: Infrazione,
    val tipoVeicolo: TipoVeicolo,
    val tipoStrada: TipoStrada,
    val conducente: Conducente,
    val velocitaLimite: Int? = null,
    val velocitaRilevata: Int? = null,
    val dataVerbale: Long,
    val recidiva: Boolean = false,
    val pagamentoEntroGiorni: Int? = null
)
