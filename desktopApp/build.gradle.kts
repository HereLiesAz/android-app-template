import org.jetbrains.compose.desktop.application.dsl.TargetFormat
import java.util.Properties

plugins {
    alias(libs.plugins.kotlinJvm)
    alias(libs.plugins.composeMultiplatform)
    alias(libs.plugins.composeCompiler)
    // Compose Hot Reload: `./gradlew :desktopApp:hotRun` shows shared-UI edits live. See docs/HOT_RELOAD.md.
    alias(libs.plugins.composeHotReload)
}

val versionProps = Properties().apply { rootProject.file("version.properties").inputStream().use { load(it) } }
fun vp(key: String) = versionProps.getProperty(key, "0").trim().toInt()

// Installers need MAJOR.MINOR.PATCH, and macOS rejects a MAJOR of 0, so 0.x ships as 1.x in the
// installer metadata only. The central desktop workflow may pass -PdesktopPackageVersion to override.
val desktopVersion: String = (findProperty("desktopPackageVersion") as String?)
    ?: "${maxOf(1, vp("versionMajor"))}.${vp("versionMinor")}.${vp("versionPatch")}"

dependencies {
    implementation(project(":shared"))
    implementation(compose.desktop.currentOs)
}

compose.desktop {
    application {
        mainClass = "com.hereliesaz.templateapp.desktop.MainKt"
        nativeDistributions {
            targetFormats(TargetFormat.Dmg, TargetFormat.Msi, TargetFormat.Deb)
            packageName = "TemplateApp"
            packageVersion = desktopVersion
        }
    }
}
