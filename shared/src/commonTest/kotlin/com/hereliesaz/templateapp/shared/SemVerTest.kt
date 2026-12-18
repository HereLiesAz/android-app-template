package com.hereliesaz.templateapp.shared

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNull
import kotlin.test.assertTrue

class SemVerTest {
    @Test fun parsesVersions() {
        assertEquals(listOf(1, 2, 3), SemVer.parse("v1.2.3"))
        assertEquals(listOf(0, 1, 0, 0), SemVer.parse("0.1.0.0"))
        assertEquals(listOf(2, 0), SemVer.parse("2.0-beta"))
        assertNull(SemVer.parse("nightly"))
        assertNull(SemVer.parse(""))
    }

    @Test fun comparesNumericallyNotLexically() {
        assertTrue(SemVer.isNewer("0.9.0", "0.10.0"))
        assertTrue(SemVer.isNewer("1.0", "1.0.1"))
        assertFalse(SemVer.isNewer("1.0.1", "1.0"))
        assertFalse(SemVer.isNewer("1.0.0", "v1.0"))
        assertFalse(SemVer.isNewer("1.0", "junk"))
    }
}
