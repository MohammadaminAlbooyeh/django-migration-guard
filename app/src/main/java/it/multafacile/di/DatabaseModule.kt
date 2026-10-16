package it.multafacile.di

import android.content.Context
import androidx.room.Room
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.android.qualifiers.ApplicationContext
import dagger.hilt.components.SingletonComponent
import it.multafacile.data.db.AppDatabase
import it.multafacile.data.db.MultaDao
import it.multafacile.data.db.PatenteDao
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object DatabaseModule {

    @Provides
    @Singleton
    fun provideDatabase(@ApplicationContext context: Context): AppDatabase =
        Room.databaseBuilder(context, AppDatabase::class.java, AppDatabase.DATABASE_NAME)
            .fallbackToDestructiveMigration()
            .build()

    @Provides
    fun provideMultaDao(db: AppDatabase): MultaDao = db.multaDao()

    @Provides
    fun providePatenteDao(db: AppDatabase): PatenteDao = db.patenteDao()
}
