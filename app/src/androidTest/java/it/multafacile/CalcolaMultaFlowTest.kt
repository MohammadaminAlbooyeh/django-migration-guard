package it.multafacile

import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextClearance
import androidx.compose.ui.test.performTextInput
import androidx.test.ext.junit.runners.AndroidJUnit4
import dagger.hilt.android.testing.HiltAndroidRule
import dagger.hilt.android.testing.HiltAndroidTest
import org.junit.Before
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith

@HiltAndroidTest
@RunWith(AndroidJUnit4::class)
class CalcolaMultaFlowTest {

    @get:Rule(order = 0)
    val hiltRule = HiltAndroidRule(this)

    @get:Rule(order = 1)
    val composeRule = createAndroidComposeRule<MainActivity>()

    @Before
    fun setUp() {
        hiltRule.inject()
    }

    @Test
    fun calcolaVelocita_mostraRisultato() {
        val ctx = composeRule.activity
        composeRule.onNodeWithText(ctx.getString(R.string.calcola_velocita)).performClick()
        composeRule.onNodeWithText(ctx.getString(R.string.velocita_rilevata)).performTextInput("80")
        composeRule.onNodeWithText(ctx.getString(R.string.calcola)).performClick()
        composeRule.onNodeWithText(ctx.getString(R.string.risultato)).assertIsDisplayed()
    }
}
