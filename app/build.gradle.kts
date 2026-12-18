import java.util.Properties

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.compose.compiler)
}

val baseline = Properties().apply {
    rootProject.file("version.properties").inputStream().use { load(it) }
}
val versionParts = listOf("versionMajor", "versionMinor", "versionPatch", "versionBuild")
val localVersion = versionParts.joinToString(".") { baseline.getProperty(it).trim() }
val resolvedVersionName = providers.gradleProperty("versionNameOverride")
    .orElse(providers.gradleProperty("versionName")).orElse(localVersion)
val resolvedVersionCode = providers.gradleProperty("versionCodeOverride")
    .orElse(providers.gradleProperty("versionCode")).orElse(baseline.getProperty("versionCode", "1"))
val playUpdates = providers.gradleProperty("enablePlayUpdates").map(String::toBooleanStrict).get()
val displayName = providers.gradleProperty("appName").get()
val repository = providers.gradleProperty("appRepository").get()

android {
    namespace = "com.hereliesaz.templateapp"
    // Compose 1.13 artifacts require compileSdk 37.1 or newer; targetSdk stays 37.
    compileSdk {
        version = release(37) { minorApiLevel = 2 }
    }

    defaultConfig {
        applicationId = "com.hereliesaz.templateapp"
        minSdk = 28
        targetSdk = 37
        versionCode = resolvedVersionCode.get().toInt()
        versionName = resolvedVersionName.get()
        resValue("string", "app_name", displayName)
        resValue("string", "app_repository", repository)
    }

    buildFeatures {
        compose = true
        resValues = true
    }
    sourceSets.getByName("main").kotlin.srcDir(
        if (playUpdates) "src/playUpdates/kotlin" else "src/githubUpdates/kotlin"
    )

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    buildTypes {
        getByName("release") {
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            // The central publisher injects signing credentials at build time.
        }
    }
    packaging {
        resources.excludes += "/META-INF/{AL2.0,LGPL2.1}"
    }
}

dependencies {
    implementation(project(":shared"))
    implementation(libs.activity.compose)
    implementation(libs.az.updates)
    if (playUpdates) implementation(libs.az.updates.play)
}
