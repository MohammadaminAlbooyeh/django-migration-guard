package it.multafacile.util

import java.text.NumberFormat
import java.util.Locale

private val euroFormat: NumberFormat = NumberFormat.getCurrencyInstance(Locale.ITALY)

fun Double.formatEuro(): String = euroFormat.format(this)

fun Int.formatKmh(): String = "$this km/h"
