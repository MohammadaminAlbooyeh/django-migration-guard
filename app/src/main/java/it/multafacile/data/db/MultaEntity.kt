package it.multafacile.data.db

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "multe")
data class MultaEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val infrazioneCodice: String,
    val tipoVeicolo: String,
    val tipoStrada: String,
    val importoBase: Double,
    val importoConMaggiorazioni: Double,
    val importoScontato: Double?,
    val puntiDecurtati: Int,
    val dataVerbale: Long,
    val dataScadenzaPagamento: Long,
    val pagata: Boolean = false,
    val note: String? = null
)
