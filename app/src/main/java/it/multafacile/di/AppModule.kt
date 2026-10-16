package it.multafacile.di

import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import it.multafacile.data.repository.MultaRepository
import it.multafacile.data.repository.MultaRepositoryImpl
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
abstract class AppModule {

    @Binds
    @Singleton
    abstract fun bindMultaRepository(impl: MultaRepositoryImpl): MultaRepository
}
