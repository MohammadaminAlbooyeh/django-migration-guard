package it.multafacile.data.repository

import it.multafacile.data.db.MultaDao
import it.multafacile.data.db.MultaEntity
import kotlinx.coroutines.flow.Flow
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class MultaRepositoryImpl @Inject constructor(
    private val dao: MultaDao
) : MultaRepository {

    override fun observeAll(): Flow<List<MultaEntity>> = dao.observeAll()

    override fun observePendenti(): Flow<List<MultaEntity>> = dao.observePendenti()

    override suspend fun getById(id: Long): MultaEntity? = dao.getById(id)

    override suspend fun save(multa: MultaEntity): Long = dao.insert(multa)

    override suspend fun delete(multa: MultaEntity) = dao.delete(multa)

    override suspend fun segnaComePagata(multa: MultaEntity) = dao.update(multa.copy(pagata = true))
}
