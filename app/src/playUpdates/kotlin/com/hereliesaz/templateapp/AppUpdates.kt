package com.hereliesaz.templateapp

import android.app.Activity
import com.hereliesaz.aznavrail.updates.AzUpdateChecker
import com.hereliesaz.aznavrail.updates.play.AzPlayUpdates

/** Use the shared updater; do not check the template's releases before onboarding. */
internal fun checkForAppUpdates(activity: Activity, manual: Boolean = false) {
    val repository = activity.getString(R.string.app_repository)
    if (repository == "HereLiesAz/android-app-template") return
    AzUpdateChecker.check(activity, repository, manual = manual, playSource = AzPlayUpdates)
}
