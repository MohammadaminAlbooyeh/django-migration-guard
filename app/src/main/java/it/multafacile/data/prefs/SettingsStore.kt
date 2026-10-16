package it.multafacile.data.prefs

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.intPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.map
import javax.inject.Inject
import javax.inject.Singleton

private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "settings")

@Singleton
class SettingsStore @Inject constructor(
    @ApplicationContext private val context: Context
) {
    private object Keys {
        val IS_PRO = booleanPreferencesKey("is_pro")
        val REMINDERS_ENABLED = booleanPreferencesKey("reminders_enabled")
        val REMINDER_DAYS_BEFORE = intPreferencesKey("reminder_days_before")
        val LANGUAGE = stringPreferencesKey("language")
        val ADS_CONSENT_GIVEN = booleanPreferencesKey("ads_consent_given")
    }

    val isPro: Flow<Boolean> = context.dataStore.data.map { it[Keys.IS_PRO] ?: false }
    val remindersEnabled: Flow<Boolean> = context.dataStore.data.map { it[Keys.REMINDERS_ENABLED] ?: true }
    val reminderDaysBefore: Flow<Int> = context.dataStore.data.map { it[Keys.REMINDER_DAYS_BEFORE] ?: 3 }
    val language: Flow<String> = context.dataStore.data.map { it[Keys.LANGUAGE] ?: "it" }
    val adsConsentGiven: Flow<Boolean> = context.dataStore.data.map { it[Keys.ADS_CONSENT_GIVEN] ?: false }

    suspend fun setPro(value: Boolean) = context.dataStore.edit { it[Keys.IS_PRO] = value }
    suspend fun setRemindersEnabled(value: Boolean) = context.dataStore.edit { it[Keys.REMINDERS_ENABLED] = value }
    suspend fun setReminderDaysBefore(value: Int) = context.dataStore.edit { it[Keys.REMINDER_DAYS_BEFORE] = value }
    suspend fun setLanguage(value: String) = context.dataStore.edit { it[Keys.LANGUAGE] = value }
    suspend fun setAdsConsentGiven(value: Boolean) = context.dataStore.edit { it[Keys.ADS_CONSENT_GIVEN] = value }
}
