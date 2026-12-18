package com.hereliesaz.templateapp.desktop

import androidx.compose.ui.window.Window
import androidx.compose.ui.window.application
import com.hereliesaz.templateapp.shared.App

fun main() = application {
    Window(onCloseRequest = ::exitApplication, title = "Template App") {
        App()
    }
}
