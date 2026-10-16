package it.multafacile.ui.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import it.multafacile.ui.home.HomeScreen
import it.multafacile.ui.infrazione.InfrazioneScreen
import it.multafacile.ui.pro.ProScreen
import it.multafacile.ui.punti.PuntiScreen
import it.multafacile.ui.risultato.RisultatoScreen
import it.multafacile.ui.settings.SettingsScreen
import it.multafacile.ui.storico.StoricoScreen
import it.multafacile.ui.velocita.VelocitaScreen

object Routes {
    const val HOME = "home"
    const val VELOCITA = "velocita"
    const val INFRAZIONE = "infrazione"
    const val RISULTATO = "risultato/{multaId}"
    const val PUNTI = "punti"
    const val STORICO = "storico"
    const val SETTINGS = "settings"
    const val PRO = "pro"

    fun risultato(multaId: Long) = "risultato/$multaId"
}

@Composable
fun NavGraph() {
    val navController = rememberNavController()
    NavHost(navController = navController, startDestination = Routes.HOME) {
        composable(Routes.HOME) {
            HomeScreen(
                onVelocita = { navController.navigate(Routes.VELOCITA) },
                onInfrazione = { navController.navigate(Routes.INFRAZIONE) },
                onPunti = { navController.navigate(Routes.PUNTI) },
                onStorico = { navController.navigate(Routes.STORICO) },
                onSettings = { navController.navigate(Routes.SETTINGS) },
                onPro = { navController.navigate(Routes.PRO) }
            )
        }
        composable(Routes.VELOCITA) {
            VelocitaScreen(
                onBack = { navController.popBackStack() },
                onResult = { id -> navController.navigate(Routes.risultato(id)) }
            )
        }
        composable(Routes.INFRAZIONE) {
            InfrazioneScreen(
                onBack = { navController.popBackStack() },
                onResult = { id -> navController.navigate(Routes.risultato(id)) }
            )
        }
        composable(
            route = Routes.RISULTATO,
            arguments = listOf(navArgument("multaId") { type = NavType.LongType })
        ) { backStackEntry ->
            val id = backStackEntry.arguments?.getLong("multaId") ?: -1L
            RisultatoScreen(multaId = id, onBack = { navController.popBackStack(Routes.HOME, false) })
        }
        composable(Routes.PUNTI) { PuntiScreen(onBack = { navController.popBackStack() }) }
        composable(Routes.STORICO) {
            StoricoScreen(
                onBack = { navController.popBackStack() },
                onOpen = { id -> navController.navigate(Routes.risultato(id)) }
            )
        }
        composable(Routes.SETTINGS) { SettingsScreen(onBack = { navController.popBackStack() }) }
        composable(Routes.PRO) { ProScreen(onBack = { navController.popBackStack() }) }
    }
}
