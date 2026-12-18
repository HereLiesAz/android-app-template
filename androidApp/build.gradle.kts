import java.util.Properties

plugins {
    alias(libs.plugins.androidApplication)
    alias(libs.plugins.composeCompiler)
}

// Single source of truth for the version: version.properties (the central release workflows write it).
val versionProps = Properties().apply { rootProject.file("version.properties").inputStream().use { load(it) } }
fun vp(key: String) = versionProps.getProperty(key, "0").trim().toInt()

android {
    namespace = "com.hereliesaz.templateapp"
    compileSdk {
        version = release(37) { minorApiLevel = 2 }
    }

    defaultConfig {
        applicationId = "com.hereliesaz.templateapp"
        minSdk = 28
        targetSdk = 37
        versionCode = maxOf(1, vp("versionMajor") * 1_000_000 + vp("versionMinor") * 10_000 + vp("versionPatch") * 100 + vp("versionBuild"))
        versionName = "${vp("versionMajor")}.${vp("versionMinor")}.${vp("versionPatch")}"
        // owner/repository polled for updates; empty disables the check. Set in gradle.properties.
        manifestPlaceholders["updateRepository"] = (findProperty("updateRepository") as String?).orEmpty()
    }

    buildTypes {
        release {
            // R8 shrinks and obfuscates; the central Play workflow requires its mapping.txt.
            isMinifyEnabled = true
            isShrinkResources = true
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    buildFeatures {
        compose = true
    }

    packaging {
        resources.excludes += "/META-INF/{AL2.0,LGPL2.1}"
    }
}

dependencies {
    implementation(project(":shared"))
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.work.runtime.ktx)
    implementation(libs.kotlinx.coroutines.android)

    testImplementation(libs.junit)
    testImplementation(libs.org.json)
}
