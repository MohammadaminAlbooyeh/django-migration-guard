# Keep Room entities and DAOs
-keep class it.multafacile.data.db.** { *; }

# Keep Hilt generated classes
-keep class dagger.hilt.** { *; }
-keep class * extends dagger.hilt.android.HiltAndroidApp

# Keep Kotlin metadata for reflection-based libraries
-keepattributes *Annotation*, InnerClasses, Signature, Exceptions

# Google Mobile Ads / UMP / Play Billing ship their own consumer rules; nothing extra needed.
# Strip debug logging in release.
-assumenosideeffects class android.util.Log {
    public static *** d(...);
    public static *** v(...);
}
