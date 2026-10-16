package it.multafacile.data.repository

import it.multafacile.data.db.MultaEntity
import kotlinx.coroutines.flow.Flow

interface MultaRepository {
    fun observeAll(): Flow<List<MultaEntity>>
    fun observePendenti(): Flow<List<MultaEntity>>
    suspend fun getById(id: Long): MultaEntity?
    suspend fun save(multa: MultaEntity): Long
    suspend fun delete(multa: MultaEntity)
    suspend fun segnaComePagata(multa: MultaEntity)
}
