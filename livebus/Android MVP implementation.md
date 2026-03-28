# Android MVP Implementation Steps

This document outlines the concrete steps required to build the Minimum Viable Product (MVP) for the Live Bus Widget app on Android. The strategy is to perform web scraping directly on the client device.

---

### Step 1: Set Up Development Environment

The first step is to prepare the necessary tools for development.

1.  **Download and Install Android Studio:** Get the latest version of the official IDE from the Android Developer website. It is available for Windows, macOS, and Linux.
2.  **Create a New Project:**
    *   Open Android Studio and select "New Project".
    *   Choose the **"Empty Activity"** template with **Jetpack Compose**. This is the modern, recommended toolkit for building native Android UIs.
    *   Configure the project:
        *   **Name:** `LiveBusWidget`
        *   **Language:** **Kotlin**
        *   **Minimum SDK:** API 26 (Android 8.0 "Oreo") or higher to ensure broad device compatibility.

---

### Step 2: Add Required Libraries (Dependencies)

To replicate the Python script's functionality, we need to add the equivalent libraries for networking and HTML parsing.

Open the app-level `build.gradle.kts` file and add the following dependencies:

```kotlin
// For making HTTP network requests (replaces Python's `requests`)
implementation("com.squareup.okhttp3:okhttp:4.12.0")

// For parsing HTML (replaces Python's `BeautifulSoup`)
implementation("org.jsoup:jsoup:1.17.2")

// For modern, asynchronous programming (to handle network calls off the main thread)
implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.8.0")

// For parsing the JSON response from the VDL API
implementation("com.squareup.moshi:moshi-kotlin:1.15.1")
```

After adding these lines, click the **"Sync Now"** banner that appears in Android Studio to download and integrate the libraries.

---

### Step 3: Translate Python Scraping Logic to Kotlin

This is the core task of translating the logic from `live_bus_times.py` into a Kotlin class. This class will handle all network operations and parsing.

1.  Create a new Kotlin file named `VdlScraper.kt`.
2.  Implement the two-step scraping process within a `suspend` function to ensure network calls are performed on a background thread using Kotlin Coroutines.
3.  Use `OkHttp` to make the HTTP requests to the VDL website and the real-time API.
4.  Use `Jsoup` to parse the HTML responses to find the `station_id` and then to extract the final departure details.
5.  Use `Moshi` to parse the intermediate JSON response that contains the departure HTML.

---

### Step 4: Implement the Basic App UI

Create a simple user interface to test and display the scraped data.

1.  **Design the UI with Jetpack Compose:**
    *   Use a `Text` composable to show the current status (e.g., "Loading...", "Error", or the last update time).
    *   Use a `LazyColumn` to efficiently display the list of `Departure` objects.
2.  **Fetch and Display Data:**
    *   In your `MainActivity.kt`, use a `ViewModel` and a coroutine (`viewModelScope.launch`) to call the `VdlScraper.getLiveDepartures()` function.
    *   Observe the state (loading, success, error) from the `ViewModel` and update the Compose UI accordingly.

---

### Step 5: Develop the Home Screen Widget

The final step is to create the widget that provides the "at a glance" functionality.

1.  **Add an App Widget Provider:** In Android Studio, use the menu: `File > New > Widget > App Widget`. This will generate the necessary boilerplate code, including an `AppWidgetProvider` class and layout files.
2.  **Design the Widget Layout:** Create a simple `RemoteViews` layout that can display a few upcoming bus departures.
3.  **Implement Refresh Logic:**
    *   Use **`WorkManager`** to schedule a periodic background task (e.g., every 15-30 minutes). This task will execute the scraping logic.
    *   Upon successful data fetching, the background worker will update the widget's view using `AppWidgetManager`.
4.  **Add a Manual Refresh Button:** Add a refresh icon to the widget layout. Configure a `PendingIntent` that, when tapped, triggers an immediate `OneTimeWorkRequest` to refresh the data on demand.