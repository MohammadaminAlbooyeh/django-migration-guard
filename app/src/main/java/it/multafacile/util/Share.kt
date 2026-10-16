package it.multafacile.util

import android.content.Context
import android.content.Intent
import it.multafacile.rules.model.MultaResult

fun Context.shareResult(result: MultaResult) {
    val text = buildString {
        appendLine("MultaFacile - Calcolo multa")
        appendLine("Importo: ${result.importoConMaggiorazioni.formatEuro()}")
        result.importoScontato?.let { appendLine("Con sconto 5 giorni: ${it.formatEuro()}") }
        appendLine("Punti decurtati: ${result.puntiDecurtati}")
        appendLine("Punti residui: ${result.puntiResidui}")
        result.sospensionePatenteGiorni?.let {
            appendLine("Sospensione patente: ${it.first}-${it.last} giorni")
        }
        result.dettagli.forEach { appendLine(it) }
    }
    val intent = Intent(Intent.ACTION_SEND).apply {
        type = "text/plain"
        putExtra(Intent.EXTRA_TEXT, text)
    }
    startActivity(Intent.createChooser(intent, null))
}
