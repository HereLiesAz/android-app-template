package com.hereliesaz.templateapp

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class UpdateCheckerTest {
    private val json = """{"tag_name":"0.2.0","name":"Second","html_url":"https://github.com/o/r/releases/tag/0.2.0","draft":false,"prerelease":false}"""

    @Test fun parsesRelease() {
        val r = UpdateChecker.parseRelease(json)!!
        assertEquals("0.2.0", r.tag)
        assertEquals("Second", r.name)
    }

    @Test fun ignoresDraftsPrereleasesAndGarbage() {
        assertNull(UpdateChecker.parseRelease(json.replace("\"prerelease\":false", "\"prerelease\":true")))
        assertNull(UpdateChecker.parseRelease(json.replace("\"draft\":false", "\"draft\":true")))
        assertNull(UpdateChecker.parseRelease("not json"))
        assertNull(UpdateChecker.parseRelease("{}"))
    }

    @Test fun notifiesOncePerTag() {
        val r = ReleaseInfo("0.2.0", "n", "https://u")
        assertTrue(UpdateChecker.shouldNotify("0.1.0", r, null))
        assertFalse(UpdateChecker.shouldNotify("0.1.0", r, "0.2.0"))
        assertFalse(UpdateChecker.shouldNotify("0.2.0", r, null))
        assertTrue(UpdateChecker.shouldNotify("0.1.0", r.copy(tag = "0.3.0"), "0.2.0"))
    }
}
