package com.hereliesaz.templateapp

import android.app.Application

class TemplateApp : Application() {
    override fun onCreate() {
        super.onCreate()
        UpdateChecker.schedule(this)
    }
}
