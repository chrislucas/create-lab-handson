package dev.handson.labkit.ui

import androidx.compose.ui.window.ComposeUIViewController

/** Chamado pelo Swift (iosApp/iosApp/ContentView.swift) como MainViewControllerKt.MainViewController(). */
@Suppress("ktlint:standard:function-naming", "FunctionName")
fun MainViewController() = ComposeUIViewController { App() }
