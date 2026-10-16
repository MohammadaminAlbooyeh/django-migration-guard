package it.multafacile.rules

import it.multafacile.rules.model.TipoStrada

data class EccessoVelocitaEsito(
    val eccessoKmh: Int,
    val importoMinimo: Double,
    val importoMassimo: Double,
    val puntiDecurtati: Int,
    val sospensionePatenteGiorni: IntRange?
)

object VelocitaRules {

    fun calcolaEccesso(limite: Int, rilevata: Int): Int =
        (rilevata - limite).coerceAtLeast(0)

    fun valuta(tipoStrada: TipoStrada, limite: Int, rilevata: Int): EccessoVelocitaEsito {
        val eccesso = calcolaEccesso(limite, rilevata)
        return when {
            eccesso <= 10 -> EccessoVelocitaEsito(eccesso, 42.0, 173.0, 0, null)
            eccesso <= 40 -> EccessoVelocitaEsito(eccesso, 173.0, 694.0, 3, null)
            eccesso <= 60 -> EccessoVelocitaEsito(eccesso, 543.0, 2170.0, 6, 15..30)
            else -> EccessoVelocitaEsito(eccesso, 845.0, 3382.0, 10, 180..360)
        }
    }
}
