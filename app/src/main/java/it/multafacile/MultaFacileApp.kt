package it.multafacile

import android.app.Application
import dagger.hilt.android.HiltAndroidApp
import it.multafacile.reminder.NotificationHelper

@HiltAndroidApp
class MultaFacileApp : Application() {

    override fun onCreate() {
        super.onCreate()
        NotificationHelper.createChannel(this)
    }
}
