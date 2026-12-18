# Axpo AEMET Weather API

A Python web service that provides aggregated historical weather data from the Spanish Antarctic stations (Juan Carlos I and Gabriel de Castilla), sourced from the AEMET OpenData API.

Built for energy traders in Madrid: the data is collected in Antarctica but aggregated in `Europe/Madrid` time, because the business decisions are made there.

## Features
- **Domain-Driven Design:** Clean separation into Presentation, Application, Domain, and Infrastructure layers.
- **Timezone-Aware Aggregation:** Correctly handles Daylight Saving Time (DST) transitions (23h and 25h days) using `pandas` and `zoneinfo`.
- **Resilience:** Implements a disk-based cache with a 1-hour TTL and exponential backoff retries to prevent overloading the source AEMET API.
- **Type Safety:** Built with FastAPI and Pydantic for strict request/response validation.
- **Full-Stack:** Includes a React + TypeScript dashboard (Vite + Recharts) to visualize the time-series data.

## Prerequisites
- Python 3.13+
- `uv` (for dependency management)
- Node.js & npm (for the frontend)
## Backend Setup & Running

> ⚠️ **CRITICAL: You need a real AEMET API Key!**
> This API fetches live data, so it requires a valid key. If you don't add it, you will get a `401 Unauthorized` error.
> 
> 1. Get a free key here: [AEMET OpenData](https://opendata.aemet.es/centrodedescargas/obtenerAPIKey)
> 2. Create a `.env` file in the root folder and paste your key inside:
>    ```env
>    AEMET_API_KEY=paste_your_real_key_here
>    ```

1. **Clone the repository:**
   ```bash
   git clone https://github.com/neena9940/axpo-aemet-challenge.git
   cd axpo-aemet-challenge