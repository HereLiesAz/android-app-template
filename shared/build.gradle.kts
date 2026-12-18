import java.util.Properties
import org.jetbrains.compose.desktop.application.dsl.TargetFormat
import org.jetbrains.kotlin.gradle.dsl.JvmTarget
import org.jetbrains.kotlin.gradle.ExperimentalWasmDsl

plugins {
    alias(libs.plugins.kotlin.multiplatform)
    alias(libs.plugins.android.kmp.library)
    alias(libs.plugins.compose.multiplatform)
    alias(libs.plugins.compose.compiler)
}

val pwaEnabled = providers.gradleProperty("enablePwa").map(String::toBooleanStrict).get()
val baseline = Properties().apply {
    rootProject.file("version.properties").inputStream().use { load(it) }
}
val fullVersion = providers.environmentVariable("RELEASE_VERSION")
    .orElse(providers.gradleProperty("versionNameOverride"))
    .orElse(listOf("versionMajor", "versionMinor", "versionPatch", "versionBuild")
        .joinToString(".") { baseline.getProperty(it).trim() }).get()
require(Regex("""\d+\.\d+\.\d+\.\d+""").matches(fullVersion)) { "Expected canonical four-part version" }
val installerVersion = fullVersion.substringBeforeLast('.')
val appName = providers.gradleProperty("appName").get()
val desktopPackage = "com.hereliesaz.templateapp"

kotlin {
    android {
        namespace = "com.hereliesaz.templateapp.shared"
        // Compose 1.13 artifacts require compileSdk 37.1 or newer.
        compileSdk {
            version = release(37) { minorApiLevel = 2 }
        }
        minSdk = 28
        compilerOptions { jvmTarget.set(JvmTarget.JVM_17) }
    }
    // Required for the bundled Compose Hot Reload plugin; not a publishing switch.
    jvm("desktop") {
        compilerOptions { jvmTarget.set(JvmTarget.JVM_17) }
    }
    jvmToolchain(21)

    if (pwaEnabled) {
        @OptIn(ExperimentalWasmDsl::class)
        wasmJs {
            outputModuleName = "templateApp"
            browser { commonWebpackConfig { outputFileName = "templateApp.js" } }
            binaries.executable()
        }
    }

    sourceSets {
        commonMain.dependencies {
            implementation(compose.runtime)
            implementation(compose.foundation)
            implementation(compose.material3)
            implementation(compose.ui)
        }
        commonTest.dependencies { implementation(kotlin("test")) }
        val desktopMain by getting {
            dependencies { implementation(compose.desktop.currentOs) }
        }
    }
}

compose.desktop {
    application {
        mainClass = "com.hereliesaz.templateapp.DesktopMainKt"
        nativeDistributions {
            targetFormats(TargetFormat.Dmg, TargetFormat.Msi, TargetFormat.Deb, TargetFormat.Rpm)
            packageName = appName.replace(" ", "")
            packageVersion = installerVersion
            description = appName
            vendor = "HereLiesAz"
            macOS {
                bundleID = desktopPackage
                // macOS requires a positive major. Keep this mapping monotonic.
                packageVersion = installerVersion.split('.').let {
                    listOf(it[0].toInt() + 1, it[1], it[2]).joinToString(".")
                }
            }
            windows {
                upgradeUuid = "d70b696f-b4b7-44e9-aec6-1eb85a7711b8"
                perUserInstall = true
            }
            linux { packageName = "template-app" }
        }
    }
}
