package it.multafacile.reminder

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import it.multafacile.R

class ReminderReceiver : BroadcastReceiver() {

    override fun onReceive(context: Context, intent: Intent) {
        val multaId = intent.getLongExtra(EXTRA_MULTA_ID, -1L)
        if (multaId < 0) return
        val importo = intent.getStringExtra(EXTRA_IMPORTO) ?: ""
        NotificationHelper.showScadenza(
            context = context,
            multaId = multaId,
            titolo = context.getString(R.string.reminder_title),
            testo = context.getString(R.string.reminder_body, importo)
        )
    }

    companion object {
        const val EXTRA_MULTA_ID = "extra_multa_id"
        const val EXTRA_IMPORTO = "extra_importo"
    }
}
