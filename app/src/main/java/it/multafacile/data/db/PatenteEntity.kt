package it.multafacile.data.db

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "patenti")
data class PatenteEntity(
    @PrimaryKey(autoGenerate = true) val id: Long = 0,
    val nome: String,
    val numeroPatente: String,
    val puntiAttuali: Int,
    val neopatentato: Boolean,
    val dataConseguimento: Long?
)
