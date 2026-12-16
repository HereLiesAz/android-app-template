package com.hereliesaz.templateapp

import androidx.compose.ui.window.Window
import androidx.compose.ui.window.application

/** Desktop entry point and local Hot Reload sandbox. */
fun main() = application {
    Window(onCloseRequest = ::exitApplication, title = "Template App") {
        TemplateApp()
    }
}
