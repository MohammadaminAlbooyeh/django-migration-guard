package it.multafacile.data.db

import androidx.room.TypeConverter

class Converters {

    @TypeConverter
    fun fromIntRange(range: IntRange?): String? =
        range?.let { "${it.first}-${it.last}" }

    @TypeConverter
    fun toIntRange(value: String?): IntRange? =
        value?.split("-")?.takeIf { it.size == 2 }?.let {
            it[0].toInt()..it[1].toInt()
        }
}
