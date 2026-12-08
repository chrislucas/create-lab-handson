package dev.handson.labkit.core.navigation

import androidx.navigation3.runtime.NavKey
import kotlinx.serialization.Serializable

/** Chaves de navegação. @Serializable permite que o back stack sobreviva à morte de processo. */
@Serializable
data object HomeDestination : NavKey

// Uma chave por lab. Renomeie/acrescente conforme o plano do GUIA.md.
@Serializable
data object Lab1Destination : NavKey

@Serializable
data object Lab2Destination : NavKey
