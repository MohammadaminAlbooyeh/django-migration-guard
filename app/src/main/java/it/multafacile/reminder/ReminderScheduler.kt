package it.multafacile.reminder

import android.app.AlarmManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import dagger.hilt.android.qualifiers.ApplicationContext
import it.multafacile.data.db.MultaEntity
import it.multafacile.util.formatEuro
import java.util.concurrent.TimeUnit
import javax.inject.Inject
import javax.inject.Singleton

@Singleton
class ReminderScheduler @Inject constructor(
    @ApplicationContext private val context: Context
) {
    private val alarmManager = context.getSystemService(AlarmManager::class.java)

    fun schedule(multa: MultaEntity, giorniPrima: Int) {
        val triggerAt = multa.dataScadenzaPagamento - TimeUnit.DAYS.toMillis(giorniPrima.toLong())
        if (triggerAt <= System.currentTimeMillis()) return

        val pendingIntent = buildPendingIntent(multa)
        if (alarmManager.canScheduleExactAlarms()) {
            alarmManager.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAt, pendingIntent)
        } else {
            alarmManager.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, triggerAt, pendingIntent)
        }
    }

    fun cancel(multa: MultaEntity) {
        alarmManager.cancel(buildPendingIntent(multa))
    }

    fun rescheduleAll(multe: List<MultaEntity>, giorniPrima: Int) {
        multe.filter { !it.pagata }.forEach { schedule(it, giorniPrima) }
    }

    private fun buildPendingIntent(multa: MultaEntity): PendingIntent {
        val intent = Intent(context, ReminderReceiver::class.java).apply {
            putExtra(ReminderReceiver.EXTRA_MULTA_ID, multa.id)
            putExtra(ReminderReceiver.EXTRA_IMPORTO, multa.importoConMaggiorazioni.formatEuro())
        }
        return PendingIntent.getBroadcast(
            context, multa.id.toInt(), intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
    }
}
