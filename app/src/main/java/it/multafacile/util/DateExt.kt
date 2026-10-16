package it.multafacile.util

import java.time.Instant
import java.time.LocalDate
import java.time.ZoneId
import java.time.format.DateTimeFormatter
import java.time.temporal.ChronoUnit

private val dateFormatter: DateTimeFormatter = DateTimeFormatter.ofPattern("dd/MM/yyyy")

fun Long.toLocalDate(): LocalDate =
    Instant.ofEpochMilli(this).atZone(ZoneId.systemDefault()).toLocalDate()

fun LocalDate.toEpochMillis(): Long =
    atStartOfDay(ZoneId.systemDefault()).toInstant().toEpochMilli()

fun Long.formatDate(): String = toLocalDate().format(dateFormatter)

fun Long.giorniDaOggi(): Int =
    ChronoUnit.DAYS.between(toLocalDate(), LocalDate.now()).toInt()

fun Long.plusGiorni(giorni: Int): Long = toLocalDate().plusDays(giorni.toLong()).toEpochMillis()
