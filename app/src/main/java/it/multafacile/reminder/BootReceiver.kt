package it.multafacile.reminder

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import dagger.hilt.android.AndroidEntryPoint
import it.multafacile.data.prefs.SettingsStore
import it.multafacile.data.repository.MultaRepository
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.launch
import javax.inject.Inject

@AndroidEntryPoint
class BootReceiver : BroadcastReceiver() {

    @Inject lateinit var repository: MultaRepository
    @Inject lateinit var scheduler: ReminderScheduler
    @Inject lateinit var settings: SettingsStore

    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action != Intent.ACTION_BOOT_COMPLETED) return
        val pending = goAsync()
        CoroutineScope(Dispatchers.IO).launch {
            try {
                if (settings.remindersEnabled.first()) {
                    val giorni = settings.reminderDaysBefore.first()
                    scheduler.rescheduleAll(repository.observePendenti().first(), giorni)
                }
            } finally {
                pending.finish()
            }
        }
    }
}
