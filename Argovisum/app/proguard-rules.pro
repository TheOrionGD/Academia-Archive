# ARCore / Sceneview Rules
-keep class com.google.ar.core.** { *; }
-keep class io.github.sceneview.** { *; }
-keep class com.google.ar.sceneform.** { *; }
-dontwarn com.google.ar.core.**

# Hilt / Dagger Rules
-keep class * extends androidx.lifecycle.ViewModel
-keep class * { @dagger.hilt.android.lifecycle.HiltViewModel *; }
-keep @dagger.hilt.android.lifecycle.HiltViewModel class *

# Retrofit / OkHttp / Gson
-keepattributes Signature, InnerClasses, AnnotationDefault
-keepattributes *Annotation*
-dontwarn retrofit2.**
-keep class retrofit2.** { *; }
-keep class com.google.gson.** { *; }
-keep class com.idianfuture.argovisum.data.remote.models.** { *; }
-keep class com.idianfuture.argovisum.domain.models.** { *; }

# Navigation Compose
-keepnames class * extends androidx.navigation.NavArgs

# Room
-keep class * extends androidx.room.RoomDatabase
-dontwarn androidx.room.paging.**
