package com.hereliesaz.templateapp

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.core.content.edit
import androidx.core.net.toUri
import androidx.work.CoroutineWorker
import androidx.work.Constraints
import androidx.work.ExistingPeriodicWorkPolicy
import androidx.work.NetworkType
import androidx.work.PeriodicWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.WorkerParameters
import com.hereliesaz.templateapp.shared.SemVer
import org.json.JSONObject
import java.net.HttpURLConnection
import java.net.URL
import java.util.concurrent.TimeUnit

/** A published release, as far as update checking cares. */
data class ReleaseInfo(val tag: String, val name: String, val pageUrl: String)

/**
 * Daily check of GitHub Releases for a newer build; leaves one notification per release.
 * Repository comes from the `updateRepository` Gradle property (manifest meta-data). Empty = off.
 * Sends no user data. Announces updates; it never downloads or installs anything.
 */
object UpdateChecker {
    private const val CHANNEL = "updates"
    private const val NOTIFICATION_ID = 0x5F02
    private const val WORK = "update-check"

    sealed interface Outcome {
        data object UpToDate : Outcome
        data class Available(val release: ReleaseInfo) : Outcome
        data class Failed(val reason: String) : Outcome
    }

    /** Latest-release JSON from the GitHub API. Drafts and prereleases are ignored. */
    fun parseRelease(json: String): ReleaseInfo? = runCatching {
        val o = JSONObject(json)
        if (o.optBoolean("draft") || o.optBoolean("prerelease")) return null
        val tag = o.getString("tag_name")
        ReleaseInfo(tag, o.optString("name").ifBlank { tag }, o.getString("html_url"))
    }.getOrNull()

    /** Notify only for a newer release we have not already announced. */
    fun shouldNotify(current: String, release: ReleaseInfo, lastNotifiedTag: String?): Boolean =
        SemVer.isNewer(current, release.tag) && release.tag != lastNotifiedTag

    private fun prefs(c: Context) = c.getSharedPreferences("updates", Context.MODE_PRIVATE)

    fun repository(c: Context): String =
        c.packageManager.getApplicationInfo(c.packageName, PackageManager.GET_META_DATA).metaData?.getString("update_repository").orEmpty().trim()

    fun currentVersion(c: Context): String = c.packageManager.getPackageInfo(c.packageName, 0).versionName.orEmpty()

    /** Network call: run off the main thread. No release published (404) counts as up to date. */
    fun check(c: Context): Outcome {
        val repo = repository(c)
        if (!Regex("[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+").matches(repo)) return Outcome.UpToDate
        val conn = URL("https://api.github.com/repos/$repo/releases/latest").openConnection() as HttpURLConnection
        return try {
            conn.connectTimeout = 10_000
            conn.readTimeout = 15_000
            conn.setRequestProperty("Accept", "application/vnd.github+json")
            conn.setRequestProperty("User-Agent", "update-check")
            when (conn.responseCode) {
                404 -> Outcome.UpToDate
                200 -> {
                    val rel = parseRelease(conn.inputStream.use { it.readBytes().toString(Charsets.UTF_8) })
                    if (rel != null && SemVer.isNewer(currentVersion(c), rel.tag)) Outcome.Available(rel) else Outcome.UpToDate
                }
                else -> Outcome.Failed("GitHub answered ${conn.responseCode}")
            }
        } catch (e: Exception) {
            Outcome.Failed(e.message ?: "Network error")
        } finally {
            conn.disconnect()
        }
    }

    /** Posts the notification once per release tag. Returns true if one was posted. */
    fun notifyIfNew(c: Context, release: ReleaseInfo): Boolean {
        if (!shouldNotify(currentVersion(c), release, prefs(c).getString("notified", null))) return false
        if (Build.VERSION.SDK_INT >= 33 && ContextCompat.checkSelfPermission(c, Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return false
        c.getSystemService(NotificationManager::class.java).createNotificationChannel(NotificationChannel(CHANNEL, "App updates", NotificationManager.IMPORTANCE_DEFAULT))
        val open = PendingIntent.getActivity(c, 0, Intent(Intent.ACTION_VIEW, release.pageUrl.toUri()), PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE)
        val label = c.applicationInfo.loadLabel(c.packageManager)
        val n = NotificationCompat.Builder(c, CHANNEL)
            .setSmallIcon(android.R.drawable.stat_sys_download_done)
            .setContentTitle("$label ${release.tag} is available")
            .setContentText("You have ${currentVersion(c)}. Tap to see what's new.")
            .setContentIntent(open)
            .setAutoCancel(true)
            .build()
        NotificationManagerCompat.from(c).notify(NOTIFICATION_ID, n)
        prefs(c).edit { putString("notified", release.tag) }
        return true
    }

    fun schedule(c: Context) {
        if (repository(c).isEmpty()) return
        val request = PeriodicWorkRequestBuilder<UpdateWorker>(24, TimeUnit.HOURS)
            .setConstraints(Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build())
            .build()
        WorkManager.getInstance(c).enqueueUniquePeriodicWork(WORK, ExistingPeriodicWorkPolicy.KEEP, request)
    }
}

class UpdateWorker(ctx: Context, params: WorkerParameters) : CoroutineWorker(ctx, params) {
    override suspend fun doWork(): Result = when (val o = UpdateChecker.check(applicationContext)) {
        is UpdateChecker.Outcome.Available -> { UpdateChecker.notifyIfNew(applicationContext, o.release); Result.success() }
        UpdateChecker.Outcome.UpToDate -> Result.success()
        is UpdateChecker.Outcome.Failed -> Result.retry()
    }
}
