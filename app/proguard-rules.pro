# Keep Room entities and DAOs
-keep class it.multafacile.data.db.** { *; }

# Keep Hilt generated classes
-keep class dagger.hilt.** { *; }
-keep class * extends dagger.hilt.android.HiltAndroidApp

# Keep Kotlin metadata for reflection-based libraries
-keepattributes *Annotation*, InnerClasses, Signature, Exceptions
