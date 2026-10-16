package it.multafacile.data.db

import androidx.room.Dao
import androidx.room.Delete
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Update
import kotlinx.coroutines.flow.Flow

@Dao
interface MultaDao {

    @Query("SELECT * FROM multe ORDER BY dataVerbale DESC")
    fun observeAll(): Flow<List<MultaEntity>>

    @Query("SELECT * FROM multe WHERE id = :id")
    suspend fun getById(id: Long): MultaEntity?

    @Query("SELECT * FROM multe WHERE pagata = 0 ORDER BY dataScadenzaPagamento ASC")
    fun observePendenti(): Flow<List<MultaEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(multa: MultaEntity): Long

    @Update
    suspend fun update(multa: MultaEntity)

    @Delete
    suspend fun delete(multa: MultaEntity)
}
