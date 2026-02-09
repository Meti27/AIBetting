# Soccer Betting Analysis Engine SOP

## Goal
Build a modular Python-based engine to identify "Value" in soccer betting markets by comparing statistical probabilities (Poisson Distribution) against live market odds.

## Architecture
The system consists of three main components:
1.  **Data Ingestion Module**: Fetches match history and player stats.
2.  **Statistical Core**: Calculates probabilities using Poisson Distribution and Form Factor.
3.  **Betting Engine**: Compares model probabilities with market odds to find value.

## Inputs
-   **Configuration**: `.env` file containing `FOOTBALL_DATA_API_KEY` and `ODDS_API_KEY`.
-   **Match History Data**: CSV or JSON containing historical match results (Home Team, Away Team, Home Goals, Away Goals, Date).
-   **Live Market Odds**: JSON containing current odds for upcoming matches.

## Logic
1.  **Data Ingestion**:
    -   Load historical data into a pandas DataFrame.
    -   Clean and preprocess data (handle missing values, correct team names).
2.  **Statistical Core (Poisson Model)**:
    -   Calculate Attack Strength and Defense Strength for each team.
    -   *Attack Strength* = Team's Average Goals Scored / League Average Goals Scored.
    -   *Defense Strength* = Team's Average Goals Conceded / League Average Goals Conceded.
    -   Predict Expected Goals (xG) for Match:
        -   *Home xG* = Home Attack * Away Defense * League Average Home Goals.
        -   *Away xG* = Away Attack * Home Defense * League Average Away Goals.
    -   Use Poisson Distribution to calculate probabilities for specific scorelines (0-0, 1-0, 0-1, etc.).
    -   Sum probabilities for "Under/Over" markets (e.g., Under 2.5 Goals).
3.  **Form Factor**:
    -   Weight recent 5 games more heavily in the strength calculations.
    -   Basic implementation: Calculate strengths using a weighted average where recent games have higher weights.
4.  **Value Finder**:
    -   Convert Market Odds to Implied Probability: $Implied\_Prob = 1 / Decimal\_Odds$.
    -   Calculate Edge: $Edge = Model\_Probability - Implied\_Probability$.
    -   Flag Bet if $Edge > 0$.
5.  **Kelly Criterion**:
    -   Calculate Stake using: $f* = (bp - q) / b$
        -   $f*$: Fraction of bankroll to bet.
        -   $b$: Decimal odds - 1.
        -   $p$: Model Probability.
        -   $q$: 1 - p.

## Output
-   A text-based report:
    -   **Match**: [Home Team] vs [Away Team]
    -   **Market**: [Market Name, e.g., Over 2.5 Goals]
    -   **Model Prob**: [Probability]
    -   **Implied Prob**: [Probability]
    -   **Edge**: [Edge %]
    -   **Recommended Stake**: [Stake Amount]

## Pitfalls & Warnings
-   **Data Quality**: Ensure team names match between historical data and live odds. Use a mapping dictionary if necessary.
-   **Sample Size**: Poisson model needs sufficient historical data (at least 10-20 games) to be reliable.
-   **Overfitting**: Avoid over-tuning the Form Factor weights without validation.
-   **API Limits**: Respect rate limits of the data provider.
