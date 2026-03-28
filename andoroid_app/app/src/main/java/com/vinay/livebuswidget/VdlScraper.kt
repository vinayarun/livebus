package com.vinay.livebuswidget

import com.squareup.moshi.Moshi
import com.squareup.moshi.kotlin.reflect.KotlinJsonAdapterFactory
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.OkHttpClient
import okhttp3.Request
import org.jsoup.Jsoup

/**
 * Data class to represent a single bus departure.
 */
data class Departure(val line: String, val destination: String, val time: String)

/**
 * Data class to help Moshi parse the JSON response from the VDL API.
 * The JSON structure is `{"html": "..."}`.
 */
private data class VdlApiResponse(val html: String)

/**
 * Handles the web scraping logic to fetch live bus departure times from the VDL website.
 */
class VdlScraper {

    private val client = OkHttpClient()
    private val moshi = Moshi.Builder().add(KotlinJsonAdapterFactory()).build()

    // We use a realistic User-Agent to avoid being blocked.
    private val headers = mapOf(
        "User-Agent" to "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    )

    /**
     * Fetches live departures for a given bus stop URL.
     * This is a "suspending" function, which means it must be called from a coroutine.
     * It safely performs network operations on a background thread.
     *
     * @param stopUrl The full URL of the VDL bus stop page.
     * @return A `Result` object containing either a list of `Departure`s on success or an `Exception` on failure.
     */
    suspend fun getLiveDepartures(stopUrl: String): Result<List<Departure>> = withContext(Dispatchers.IO) {
        try {
            // Step 1: Get the Station ID from the main page
            val stationId = getStationId(stopUrl)
                ?: return@withContext Result.failure(Exception("Could not find station ID on page: $stopUrl"))

            // Step 2: Call the real-time API with the found station ID
            val apiUrl = "https://www.vdl.lu/fr/bus/realtime?station=$stationId"
            val apiRequest = Request.Builder().url(apiUrl).apply { headers.forEach { addHeader(it.key, it.value) } }.build()
            val apiResponse = client.newCall(apiRequest).execute()

            if (!apiResponse.isSuccessful) {
                return@withContext Result.failure(Exception("API call failed with code: ${apiResponse.code}"))
            }

            // Step 3: Parse the JSON to get the inner HTML
            val adapter = moshi.adapter(VdlApiResponse::class.java)
            val vdlResponse = adapter.fromJson(apiResponse.body!!.source())
            val departuresHtml = vdlResponse?.html ?: return@withContext Result.success(emptyList())

            // Step 4: Parse the inner HTML to extract departure details using Jsoup
            val doc = Jsoup.parse(departuresHtml)
            val articles = doc.select("article.block-node")

            val departures = articles.mapNotNull { article ->
                val line = article.selectFirst("div.badge")?.text()
                val destination = article.selectFirst(".block-node-content > span:last-of-type")?.text()
                val time = article.selectFirst(".block-node-footer span > span")?.text()

                if (line != null && destination != null && time != null) {
                    Departure(line, destination, time.trim())
                } else {
                    null
                }
            }
            Result.success(departures)
        } catch (e: Exception) {
            // Catch any exceptions (network errors, parsing errors) and return a failure
            Result.failure(e)
        }
    }

    private fun getStationId(stopPageUrl: String): String? {
        val request = Request.Builder().url(stopPageUrl).apply { headers.forEach { addHeader(it.key, it.value) } }.build()
        val response = client.newCall(request).execute()
        if (!response.isSuccessful) return null

        val doc = Jsoup.parse(response.body!!.string())
        return doc.selectFirst("div[data-component=Realtime]")?.attr("data-station")
    }
}
