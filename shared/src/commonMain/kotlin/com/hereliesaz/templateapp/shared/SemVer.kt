package com.hereliesaz.templateapp.shared

/**
 * Version comparison shared by every target (Android's update check, and anything else that
 * compares a running version with a published one).
 */
object SemVer {
    /** "v1.2.3", "1.2", "1.2.3.4-beta" -> [1,2,3]; text after the numeric prefix is ignored; null if there is none. */
    fun parse(text: String): List<Int>? {
        val core = text.trim().removePrefix("v").removePrefix("V").takeWhile { it.isDigit() || it == '.' }
        return core.split('.').filter { it.isNotEmpty() }.mapNotNull { it.toIntOrNull() }.takeIf { it.isNotEmpty() }
    }

    /** True if [candidate] is strictly newer than [current]. Missing parts count as 0; unparseable input is never newer. */
    fun isNewer(current: String, candidate: String): Boolean {
        val a = parse(current) ?: return false
        val b = parse(candidate) ?: return false
        for (i in 0 until maxOf(a.size, b.size)) {
            val x = a.getOrElse(i) { 0 }
            val y = b.getOrElse(i) { 0 }
            if (y != x) return y > x
        }
        return false
    }
}
