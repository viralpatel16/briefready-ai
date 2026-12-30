
const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || ''
).replace(/\/$/, '')

export async function analyzeProject(requestText) {

  const controller = new AbortController()

  const timeout = setTimeout(
    () => controller.abort(),
    270000
  )

  try {

    const response = await fetch(
      `${API_BASE_URL}/api/analyze`,
      {
        method: 'POST',

        headers: {
          'Content-Type': 'application/json'
        },

        body: JSON.stringify({
          request_text: requestText
        }),

        signal: controller.signal
      }
    )

    const data = await response.json()

    if (!response.ok) {
      throw new Error(
        typeof data.detail === 'string'
          ? data.detail
          : 'Unable to analyse the request.'
      )
    }

    return data

  } catch (error) {

    if (error.name === 'AbortError') {
      throw new Error(
        'Analysis timed out. Please try again.'
      )
    }

    throw error

  } finally {

    clearTimeout(timeout)

  }
}
