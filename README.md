# Soccer Analysis Engine

A modular Python-based engine designed to identify "Value" in soccer betting markets by comparing statistical probabilities (Poisson Distribution) against live market odds.

## Project Overview

This system consists of three main components:
1.  **Data Ingestion Module**: Fetches match history, player stats, and live odds.
2.  **Statistical Core**: Calculates probabilities using Poisson Distribution and Form Factor analysis.
3.  **Betting Engine**: Compares model probabilities with market odds to find value edges and recommends stakes using the Kelly Criterion.

## Features

-   **Poisson Distribution Model**: Calculates Expected Goals (xG) and probabilities for various match outcomes.
-   **Live Odds Integration**: Compares calculated probabilities with real-time market odds.
-   **Value Identification**: Flags bets where the model's probability exceeds the implied probability of the odds.
-   **Kelly Criterion Staking**: Recommends optimal stake sizes based on the calculated edge.
-   **Parlay Optimization**: Identifies optimal combinations of value bets for accumulators.

## Installation

1.  **Clone the repository**:
    ```bash
    git clone "https://github.com/Meti27/AIBetting"
    cd <AIBetting>
    ```
s
2.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Setup**:
    Create a `.env` file in the root directory with your API keys:
    ```
    RAPIDAPI_KEY=your_rapidapi_key
    ODDS_API_KEY=your_odds_api_key
    ```
    *Note: This project uses "Free API Live Football Data" from RapidAPI and "The Odds API".*

## Usage

To run the analysis engine for today's matches:

```bash
python scripts/soccer_analysis.py
```

To run for a specific date:

```bash
python scripts/soccer_analysis.py DD/MM/YYYY
```

## Architecture

-   `scripts/soccer_analysis.py`: Main engine script orchestrating data fetching, analysis, and reporting.
-   `scripts/discovery.py`: Utility for exploring API endpoints.
-   `scripts/find_leagues.py`: Utility for identifying league IDs.
-   `scripts/debug_*.py`: Debugging scripts for API connections and data mapping.

## Logic & Methodology

The engine calculates Attack and Defense strengths for each team based on historical performance. It then uses these metrics to predict Expected Goals (xG) for upcoming matches. A Poisson distribution is applied to these xG values to generate probabilities for specific scorelines and match outcomes (e.g., Home Win, Draw, Away Win, Over/Under Goals).

These probabilities are compared against the implied probabilities derived from live bookmaker odds. If `Model Probability > Implied Probability`, an "Edge" is identified.
