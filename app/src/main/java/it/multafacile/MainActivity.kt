package it.multafacile

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import dagger.hilt.android.AndroidEntryPoint
import it.multafacile.ads.ConsentManager
import it.multafacile.ui.navigation.NavGraph
import it.multafacile.ui.theme.MultaFacileTheme
import javax.inject.Inject

@AndroidEntryPoint
class MainActivity : ComponentActivity() {

    @Inject
    lateinit var consentManager: ConsentManager

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        consentManager.requestConsentIfNeeded(this)
        setContent {
            MultaFacileTheme {
                NavGraph()
            }
        }
    }
}
