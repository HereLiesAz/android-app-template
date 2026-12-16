pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}

plugins {
    id("org.gradle.toolchains.foojay-resolver-convention") version "1.2.0"
}

dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
        exclusiveContent {
            forRepository { maven("https://raw.githubusercontent.com/HereLiesAz/AzNavRail/update-maven/") }
            filter {
                includeModule("com.github.HereLiesAz.AzNavRail", "aznavrail-updates")
                includeModule("com.github.HereLiesAz.AzNavRail", "aznavrail-updates-play")
            }
        }
    }
}

rootProject.name = "TemplateApp"
include(":app", ":shared")
