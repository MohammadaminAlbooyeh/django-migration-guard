package it.multafacile.data.db

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import androidx.room.Update
import kotlinx.coroutines.flow.Flow

@Dao
interface PatenteDao {

    @Query("SELECT * FROM patenti LIMIT 1")
    fun observeCurrent(): Flow<PatenteEntity?>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insert(patente: PatenteEntity): Long

    @Update
    suspend fun update(patente: PatenteEntity)
}
