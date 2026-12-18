pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

dependencyResolutionManagement {
    // The Kotlin/Wasm toolchain registers project repositories to download Node.js and Yarn for :webApp,
    // which FAIL_ON_PROJECT_REPOS rejects. Everything else still resolves from the repositories below.
    repositoriesMode.set(RepositoriesMode.PREFER_PROJECT)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "TemplateApp"
include(":shared", ":androidApp", ":desktopApp", ":webApp")
