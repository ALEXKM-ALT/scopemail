package com.scopemail

import androidx.compose.ui.window.Window
import androidx.compose.ui.window.application
import com.scopemail.app.shared.ui.App

fun main() = application {
    Window(
        onCloseRequest = ::exitApplication,
        title = "Scopemail",
    ) {
        App()
    }
}
