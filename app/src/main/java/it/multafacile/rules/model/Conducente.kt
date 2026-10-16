package it.multafacile.rules.model

data class Conducente(
    val nome: String = "",
    val numeroPatente: String = "",
    val puntiAttuali: Int = 20,
    val neopatentato: Boolean = false,
    val dataConseguimentoPatente: Long? = null
)
