# Soccer Analysis Advanced Directive (2026 Season)

## 1. Goal
Upgrade the betting engine to include **Real-Time Lineup** and **League Standing** analysis. This moves beyond pure statistical models to incorporate "Game State" and "Team News" factors.

## 2. Data Chain Logic (The ID Bridge)
To access specific lineups and standings, we must follow a strict data chain:
1.  **Step 1**: Call `football-get-all-matches-by-date` (or similar) to get the daily schedule.
2.  **Step 2**: specific attributes from the match object:
    -   `eventid`: Used for Lineups.
    -   `leagueid`: Used for Standings.
3.  **Step 3**: Call specific endpoints:
    -   **Lineups**: `https://free-api-live-football-data.p.rapidapi.com/football-get-hometeam-lineup?eventid={eventid}` (and away team).
    -   **Standings**: `https://free-api-live-football-data.p.rapidapi.com/football-get-standing-all?leagueid={leagueid}`.

## 3. Statistical Weighting Rules (The "Impact" Rules)

### A. Lineup Analysis
**Trigger**: When lineup data is available (confirmed lineups usually ~1h before KO).

1.  **Key Player Absence Penalty**:
    -   **Condition**: If a team's **Top Scorer** (defined by stats) or **Primary Goalkeeper** is NOT in `start_xi`.
    -   **Action**: Apply a **-15% Penalty** to that team's Expected Goals (xG).
        -   `new_xg = old_xg * 0.85`

2.  **Rotated Squad Indicator**:
    -   **Condition**: If a team has **>4 changes** from their "Standard XI" (or previous match).
    -   **Action**: Increase probability of **Upset (X2)**.
        -   This might be complex to track "previous match" perfectly without huge data.
        -   *Simplified Rule*: If >4 "Non-Regulars" start (players with <50% starts), flag as "Rotated".
        -   *Effect*: Reduce Win Probability by 10%, slight boost to Draw/Loss.

### B. Motivation Analysis (Standings)
**Trigger**: Based on League Table Position.

1.  **High Motivation**:
    -   Teams in **Positions 1-4** (Champions League/Title race).
    -   Teams in **Bottom 3** (Relegation battle).

2.  **Dead Rubber (Low Motivation)**:
    -   Teams in **Mid-Table** (e.g., 9th to 13th) AND **>10 points** gap from any significant boundary (Top 4 or Bottom 3).

3.  **The "Must Win" Bonus**:
    -   **Condition**: High Motivation Team vs. Dead Rubber Team.
    -   **Action**: Adjust Win Probability by **+10%** for the motivated team.
        -   `P(Win)_new = P(Win)_old + 0.10` (Cap at 0.95).
        -   Normalize other probabilities accordingly.

## 4. Strategic Advice Output
Every bet recommendation must include a **Context Note** explaining *why* the value exists or is adjusted.

**Format**:
> "Value found on [Team A]. Note: [Team B] is missing their starting GK. [Team A] is fighting relegation (High Motivation)."

## 5. API Considerations
-   **Rate Limits**: These extra calls (2x Lineups + 1x Standing per match) will triple API usage.
-   **Caching**: Standings should be cached per league per day. Lineups are volatile and should be fetched fresh if close to kickoff, but can be skipped if >1h out (as they won't be confirmed).
-   **2026 Sync**: Ensure `season` parameters in API calls default to '2026' or '2025' depending on the league calendar.
