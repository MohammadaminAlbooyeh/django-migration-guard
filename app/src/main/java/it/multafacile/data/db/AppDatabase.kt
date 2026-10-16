package it.multafacile.data.db

import androidx.room.Database
import androidx.room.RoomDatabase
import androidx.room.TypeConverters

@Database(
    entities = [MultaEntity::class, PatenteEntity::class],
    version = 1,
    exportSchema = true
)
@TypeConverters(Converters::class)
abstract class AppDatabase : RoomDatabase() {
    abstract fun multaDao(): MultaDao
    abstract fun patenteDao(): PatenteDao

    companion object {
        const val DATABASE_NAME = "multafacile.db"
    }
}
