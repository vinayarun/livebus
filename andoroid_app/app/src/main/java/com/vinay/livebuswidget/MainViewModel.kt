package com.vinay.livebuswidget

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch

/**
 * Represents the different states of our main UI.
 * @param isLoading True when a network request is in progress.
 * @param departures The list of departures on a successful fetch.
 * @param error A message describing the error if the fetch fails.
 */
data class MainUiState(
    val isLoading: Boolean = false,
    val departures: List<Departure> = emptyList(),
    val error: String? = null
)

/**
 * The ViewModel for MainActivity. It fetches data from the VdlScraper and provides
 * the UI state to be displayed by Jetpack Compose.
 */
class MainViewModel : ViewModel() {

    private val scraper = VdlScraper()

    // Private mutable state that can be updated within the ViewModel
    private val _uiState = MutableStateFlow(MainUiState())
    // Public immutable state that the UI can observe for changes
    val uiState: StateFlow<MainUiState> = _uiState.asStateFlow()

    /**
     * Fetches the departures for a given URL.
     * It updates the uiState to reflect the loading, success, or error states.
     */
    fun fetchDepartures(stopUrl: String) {
        // Launch a coroutine in the ViewModel's scope
        viewModelScope.launch {
            // Set state to loading
            _uiState.value = MainUiState(isLoading = true)

            // Call the scraper's suspend function
            val result = scraper.getLiveDepartures(stopUrl)

            // Update state based on the result
            result.onSuccess { departures ->
                _uiState.value = MainUiState(departures = departures)
            }.onFailure { error ->
                _uiState.value = MainUiState(error = error.message ?: "An unknown error occurred")
            }
        }
    }
}
