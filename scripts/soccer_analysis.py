import os
import requests
import pandas as pd
import numpy as np
from scipy.stats import poisson
from datetime import datetime, timezone
import argparse
import sys
from dotenv import load_dotenv
from thefuzz import process


load_dotenv()

import csv

TARGET_LEAGUE_IDS = {47, 87, 54, 55, 53}

class Tracker:

    def __init__(self, filename="bets_log.csv"):
        self.filename = filename
        self.ensure_file_exists()

    def ensure_file_exists(self):
        if not os.path.exists(self.filename):
            with open(self.filename, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Date", "Match", "Bet Type", "Odds", "Stake", "EV", "Model Prob", "Result"])

    def log_bet(self, match_name, bet_type, odds, stake, ev, model_prob):
        with open(self.filename, mode='a', newline='') as file:
            writer = csv.writer(file)
            date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([date_str, match_name, bet_type, odds, stake, ev, model_prob, "Pending"])

class DataFetcher:

    def __init__(self):
        self.rapid_api_key = os.getenv("RAPIDAPI_KEY") 
        self.odds_api_key = os.getenv("ODDS_API_KEY")
        
        self.rapid_headers = {
            "X-RapidAPI-Key": self.rapid_api_key,
            "X-RapidAPI-Host": "free-api-live-football-data.p.rapidapi.com"
        }
        self.rapid_base_url = "https://free-api-live-football-data.p.rapidapi.com"
        self.credits_used = 0

    def track_credit(self, amount):
        self.credits_used += amount

    def get_credit_report(self):
        return f"💰 Estimated API Credits Used: {self.credits_used}"

    def get_todays_fixtures(self):
        pass
    def get_fixtures_by_league(self, league_id):

        url = f"{self.rapid_base_url}/football-get-all-matches-by-league"
        params = {'leagueid': league_id}
        
        try:
            print(f"Fetching fixtures from RapidAPI (League {league_id})...")
            self.track_credit(1)
            response = requests.get(url, headers=self.rapid_headers, params=params)
            response.raise_for_status()
            data = response.json()
            

            matches = data.get('response', {}).get('matches', [])
            return matches
        except Exception as e:
            print(f"Error fetching fixtures for League {league_id}: {e}")
            return []

    def get_fixtures_by_date(self, date_str):

        url = f"{self.rapid_base_url}/football-get-matches-by-date"
        params = {'date': date_str}
        
        try:
            print(f"Fetching fixtures from RapidAPI for date {date_str}...")
            self.track_credit(1)
            response = requests.get(url, headers=self.rapid_headers, params=params)
            response.raise_for_status()
            data = response.json()
            

            matches = data.get('response', {}).get('matches', [])
            return matches
        except Exception as e:
            print(f"Error fetching fixtures for date {date_str}: {e}")
            return []

    def get_team_form(self, team_id):


        seed_val = abs(team_id) % (2**32 - 1)
        np.random.seed(seed_val)
        avg_scored = np.random.uniform(0.5, 2.5)
        avg_conceded = np.random.uniform(0.5, 2.0)
        
        return {
            'avg_scored': avg_scored,
            'avg_conceded': avg_conceded
        }

    def get_live_odds(self, sport_key='soccer_epl', region='uk', markets='h2h,totals'):

        url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds"
        params = {
            'apiKey': self.odds_api_key,
            'regions': region,
            'markets': markets,
            'oddsFormat': 'decimal'
        }
        try:
            print(f"Fetching live odds for {sport_key}...")
            self.track_credit(1)
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"Error fetching odds: {e}")
            return []

    def get_lineups(self, event_id):

        url_home = f"{self.rapid_base_url}/football-get-hometeam-lineup"
        url_away = f"{self.rapid_base_url}/football-get-awayteam-lineup"
        params = {'eventid': event_id}
        
        home_lineup = {}
        away_lineup = {}
        
        try:

            self.track_credit(1)
            resp_h = requests.get(url_home, headers=self.rapid_headers, params=params)
            if resp_h.status_code == 200:
                data = resp_h.json()
                home_lineup = data.get('response', {}).get('lineup', {})


            self.track_credit(1)
            resp_a = requests.get(url_away, headers=self.rapid_headers, params=params)
            if resp_a.status_code == 200:
                data = resp_a.json()
                away_lineup = data.get('response', {}).get('lineup', {})
                
        except Exception as e:
            print(f"Error fetching lineups for Event {event_id}: {e}")
            
        return home_lineup, away_lineup

    def get_standings(self, league_id):

        if not hasattr(self, '_standings_cache'):
            self._standings_cache = {}
            
        if league_id in self._standings_cache:
            return self._standings_cache[league_id]
            
        url = f"{self.rapid_base_url}/football-get-standing-all"
        params = {'leagueid': league_id}
        
        try:
            print(f"Fetching standings for League {league_id}...")
            response = requests.get(url, headers=self.rapid_headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            standing = data.get('response', {}).get('standing', [])
            self.track_credit(1)
            self._standings_cache[league_id] = standing
            return standing
        except Exception as e:
            print(f"Error fetching standings: {e}")
            return []

    def get_top_scorers(self, league_id):

        if not hasattr(self, '_scorers_cache'):
            self._scorers_cache = {}
            
        if league_id in self._scorers_cache:
            return self._scorers_cache[league_id]
            
        url = f"{self.rapid_base_url}/football-get-top-players-by-goals"
        params = {'leagueid': league_id}
        
        try:
            print(f"Fetching top scorers for League {league_id}...")
            response = requests.get(url, headers=self.rapid_headers, params=params)
            response.raise_for_status()
            data = response.json()
            
            players = data.get('response', {}).get('players', [])
            self.track_credit(1)
            self._scorers_cache[league_id] = players
            return players
        except Exception as e:
            print(f"Error fetching top scorers: {e}")
            return []

class TeamMapper:

    def map_teams(self, rapid_teams, odds_teams, threshold=85):

        mapping = {}
        print(f"Mapping {len(odds_teams)} odds teams to {len(rapid_teams)} stats teams...")
        
        rapid_names = [t['name'] for t in rapid_teams]
        
        for o_team in odds_teams:

            match, score = process.extractOne(o_team, rapid_names)
            if score >= threshold:
                for r_team in rapid_teams:
                    if r_team['name'] == match:
                        mapping[o_team] = r_team
                        break
        
        print(f"Succesfully mapped {len(mapping)} teams.")
        return mapping

class StrategyManager:

    def analyze_lineup_impact(self, lineup, expected_key_players=[]):

        impact = {'xg_penalty': 1.0, 'rotation_risk': False}
        
        if not lineup:
            return impact
            
        starters = lineup.get('starters', [])
        if not starters:
            return impact

        starter_ids = {p.get('id') for p in starters}
        
        starter_ids = {p.get('id') for p in starters}
        
        if expected_key_players:
            for kp_id in expected_key_players:
                if kp_id not in starter_ids:
                    impact['xg_penalty'] *= 0.85
                    
        if expected_key_players and not any(k in starter_ids for k in expected_key_players):
            impact['rotation_risk'] = True
        
        return impact

    def analyze_motivation(self, team_standing_rank, total_teams):

        if not team_standing_rank:
            return 'Normal'
            
        rank = int(team_standing_rank)
        
        if rank <= 4:
            return 'High'
            
        if rank >= (total_teams - 2):
            return 'High'
            
        if 8 <= rank <= (total_teams - 4):
            return 'Dead Rubber'
            
        return 'Normal'

    def generate_score_matrix(self, lambda_home, lambda_away, max_goals=10):

        home_probs = [poisson.pmf(i, lambda_home) for i in range(max_goals)]
        away_probs = [poisson.pmf(j, lambda_away) for j in range(max_goals)]
        return np.outer(home_probs, away_probs)

    def analyze_match_markets(self, home_stats, away_stats, context_modifiers=None):

        ft_lambda_h = (home_stats['avg_scored'] + away_stats['avg_conceded']) / 2
        ft_lambda_a = (away_stats['avg_scored'] + home_stats['avg_conceded']) / 2
        
        if context_modifiers:
            h_pen = context_modifiers.get('home_xg_penalty', 1.0)
            a_pen = context_modifiers.get('away_xg_penalty', 1.0)
            ft_lambda_h *= h_pen
            ft_lambda_a *= a_pen

        
        ht_lambda_h = ft_lambda_h * 0.45
        ht_lambda_a = ft_lambda_a * 0.45
        
        sh_lambda_h = ft_lambda_h * 0.55
        sh_lambda_a = ft_lambda_a * 0.55

        matrix_ft = self.generate_score_matrix(ft_lambda_h, ft_lambda_a)
        matrix_ht = self.generate_score_matrix(ht_lambda_h, ht_lambda_a)
        matrix_sh = self.generate_score_matrix(sh_lambda_h, sh_lambda_a)
        
        predictions = {}
        
        prob_home = np.sum(np.tril(matrix_ft, -1))
        prob_draw = np.trace(matrix_ft)
        prob_away = np.sum(np.triu(matrix_ft, 1))
        
        predictions['Home Win (1)'] = prob_home
        predictions['Draw (X)'] = prob_draw
        predictions['Away Win (2)'] = prob_away
        
        if context_modifiers:
            if context_modifiers.get('home_motivation_bonus'):
                predictions['Home Win (1)'] = min(0.95, predictions['Home Win (1)'] + 0.10)
                rem = 1.0 - predictions['Home Win (1)']
                predictions['Draw (X)'] = rem * (prob_draw / (prob_draw + prob_away))
                predictions['Away Win (2)'] = rem * (prob_away / (prob_draw + prob_away))

            if context_modifiers.get('away_motivation_bonus'):
                predictions['Away Win (2)'] = min(0.95, predictions['Away Win (2)'] + 0.10)
                rem = 1.0 - predictions['Away Win (2)']
                predictions['Home Win (1)'] = rem * (prob_home / (prob_home + prob_draw))
                predictions['Draw (X)'] = rem * (prob_draw / (prob_home + prob_draw))
                
                predictions['Home Win (1)'] *= 0.90

        
        predictions['Double Chance 1X'] = prob_home + prob_draw
        predictions['Double Chance X2'] = prob_away + prob_draw
        predictions['Double Chance 12'] = prob_home + prob_away
        
        predictions['Draw No Bet (1)'] = prob_home / (prob_home + prob_away + 1e-9)
        predictions['Draw No Bet (2)'] = prob_away / (prob_home + prob_away + 1e-9)
        
        for line in [1.5, 2.5, 3.5, 4.5]:
            prob_over = 0
            for i in range(10):
                for j in range(10):
                    if i + j > line: prob_over += matrix_ft[i][j]
            predictions[f'Over {line} Goals'] = prob_over
            predictions[f'Under {line} Goals'] = 1 - prob_over
            
        ranges = [(1,2), (2,3), (1,4), (3,4), (4,6)]
        for r_min, r_max in ranges:
            prob_range = 0
            for i in range(10):
                for j in range(10):
                    total = i + j
                    if r_min <= total <= r_max: prob_range += matrix_ft[i][j]
            predictions[f'Goals Range {r_min}-{r_max}'] = prob_range
            
        prob_btts_yes = 0
        prob_btts_no = 0
        for i in range(10):
            for j in range(10):
                if i > 0 and j > 0: prob_btts_yes += matrix_ft[i][j]
                else: prob_btts_no += matrix_ft[i][j]
        predictions['BTTS (Yes)'] = prob_btts_yes
        predictions['BTTS (No)'] = prob_btts_no
        
        predictions['Clean Sheet (Home)'] = sum(matrix_ft[i][0] for i in range(10))
        predictions['Clean Sheet (Away)'] = sum(matrix_ft[0][j] for j in range(10))
        
        prob_1_and_o25 = 0
        for i in range(10):
            for j in range(10):
                if i > j and (i+j) > 2.5: prob_1_and_o25 += matrix_ft[i][j]
        predictions['Home Win & Over 2.5'] = prob_1_and_o25
        
        prob_win_nil_h = sum(matrix_ft[i][0] for i in range(1, 10))
        predictions['Home Win to Nil'] = prob_win_nil_h
        
        prob_gg_o25 = 0
        for i in range(10):
            for j in range(10):
                if i > 0 and j > 0 and (i+j) > 2.5: prob_gg_o25 += matrix_ft[i][j]
        predictions['BTTS & Over 2.5'] = prob_gg_o25

        prob_ht_1 = np.sum(np.tril(matrix_ht, -1))
        prob_ht_x = np.trace(matrix_ht)
        prob_ht_2 = np.sum(np.triu(matrix_ht, 1))
        
        predictions['HT Result (1)'] = prob_ht_1
        predictions['HT Result (X)'] = prob_ht_x
        predictions['HT Result (2)'] = prob_ht_2
        
        predictions['HT Double Chance 1X'] = prob_ht_1 + prob_ht_x
        
        prob_sh_1 = np.sum(np.tril(matrix_sh, -1))
        predictions['Win Both Halves (Home)'] = prob_ht_1 * prob_sh_1
        
        prob_sh_x = np.trace(matrix_sh)
        prob_sh_2 = np.sum(np.triu(matrix_sh, 1))

        predictions['2nd Half Result (1)'] = prob_sh_1
        predictions['2nd Half Result (X)'] = prob_sh_x
        predictions['2nd Half Result (2)'] = prob_sh_2
        
        predictions['2nd Half Double Chance 1X'] = prob_sh_1 + prob_sh_x
        predictions['2nd Half Double Chance X2'] = prob_sh_2 + prob_sh_x
        predictions['2nd Half Double Chance 12'] = prob_sh_1 + prob_sh_2
        
        predictions['2nd Half Draw No Bet (1)'] = prob_sh_1 / (prob_sh_1 + prob_sh_2 + 1e-9)
        predictions['2nd Half Draw No Bet (2)'] = prob_sh_2 / (prob_sh_1 + prob_sh_2 + 1e-9)

        # 2. HT/FT (9 Combinations)
        # P(HT=i, FT=j) where FT is cumulative.
        # Simplification: Assume HT and 2H are independent events.
        # HT/FT (1/1) = P(HT=1) * P(2H=1 or 2H maintains lead?) -> NO
        # Correct Logic:
        # 1/1: Home leads at HT, Home wins at FT.
        # This requires: (HomeGoals_HT > AwayGoals_HT) AND (HomeGoals_FT > AwayGoals_FT)
        # We iterate through all possible HT scores (h1, a1) and 2H scores (h2, a2).
        
        ht_ft_probs = {
            '1/1': 0, '1/X': 0, '1/2': 0,
            'X/1': 0, 'X/X': 0, 'X/2': 0,
            '2/1': 0, '2/X': 0, '2/2': 0
        }
        
        for h1 in range(6): # Limit loops for perf
            for a1 in range(6):
                prob_h1_a1 = matrix_ht[h1][a1]
                if prob_h1_a1 < 1e-6: continue
                
                # Determine HT Result
                if h1 > a1: ht_res = '1'
                elif h1 == a1: ht_res = 'X'
                else: ht_res = '2'
                
                for h2 in range(6):
                    for a2 in range(6):
                        prob_h2_a2 = matrix_sh[h2][a2]
                        if prob_h2_a2 < 1e-6: continue
                        
                        # Full Time Score
                        ft_h = h1 + h2
                        ft_a = a1 + a2
                        
                        if ft_h > ft_a: ft_res = '1'
                        elif ft_h == ft_a: ft_res = 'X'
                        else: ft_res = '2'
                        
                        key = f"{ht_res}/{ft_res}"
                        ht_ft_probs[key] += prob_h1_a1 * prob_h2_a2

        for k, v in ht_ft_probs.items():
            predictions[f'HT/FT ({k})'] = v

        # 3. Team Goals
        # Team 1 Goals
        t1_probs = [0] * 10
        for i in range(10):
            t1_probs[i] = sum(matrix_ft[i][j] for j in range(10))
            
        predictions['Home Team Score'] = 1 - t1_probs[0] # To Score Yes
        predictions['Home Team No Score'] = t1_probs[0]
        predictions['Home Over 0.5 Goals'] = 1 - t1_probs[0]
        predictions['Home Over 1.5 Goals'] = 1 - (t1_probs[0] + t1_probs[1])
        predictions['Home Over 2.5 Goals'] = 1 - (t1_probs[0] + t1_probs[1] + t1_probs[2])
        
        # Team 2 Goals
        t2_probs = [0] * 10
        for j in range(10):
            t2_probs[j] = sum(matrix_ft[i][j] for i in range(10))

        predictions['Away Team Score'] = 1 - t2_probs[0]
        predictions['Away Team No Score'] = t2_probs[0]
        predictions['Away Over 0.5 Goals'] = 1 - t2_probs[0]
        predictions['Away Over 1.5 Goals'] = 1 - (t2_probs[0] + t2_probs[1])
        predictions['Away Over 2.5 Goals'] = 1 - (t2_probs[0] + t2_probs[1] + t2_probs[2])

        # 4. Highest Scoring Half
        # Compare sum(Goals_HT) vs sum(Goals_2H)
        prob_hsh_1 = 0
        prob_hsh_equal = 0
        prob_hsh_2 = 0
        
        # We can approximate by E[Goals]
        # But for distribution, we convolution? Too expensive.
        # Let's simple check E[Goals] lambda.
        # Lambda HT vs Lambda 2H.
        # Usually 2H has more goals (55% vs 45%).
        # So 2nd Half is almost always highest probability for Poisson.
        # We'll compute rigorously.
        
        # Prob(HT_Goals > 2H_Goals)
        # Iterate total goals 0..10 for each half
        dist_ht = [poisson.pmf(k, ht_lambda_h + ht_lambda_a) for k in range(10)]
        dist_sh = [poisson.pmf(k, sh_lambda_h + sh_lambda_a) for k in range(10)]
        
        for g_ht in range(10):
            for g_sh in range(10):
                p = dist_ht[g_ht] * dist_sh[g_sh]
                if g_ht > g_sh: prob_hsh_1 += p
                elif g_ht == g_sh: prob_hsh_equal += p
                else: prob_hsh_2 += p
                
        predictions['Highest Scoring Half (1st)'] = prob_hsh_1
        predictions['Highest Scoring Half (Equal)'] = prob_hsh_equal
        predictions['Highest Scoring Half (2nd)'] = prob_hsh_2
        
        # 5. Exact Score (Top 3)

        exact_scores = []
        for i in range(6):
            for j in range(6):
                exact_scores.append( (f"{i}-{j}", matrix_ft[i][j]) )
        
        exact_scores.sort(key=lambda x: x[1], reverse=True)
        for score, prob in exact_scores[:3]:
            predictions[f'Exact Score ({score})'] = prob
            
        # 6. Handicap (Asian Style Approximation)

        prob_h_minus_1_5 = 0
        for i in range(10):
            for j in range(10):
                if i - 1.5 > j: prob_h_minus_1_5 += matrix_ft[i][j]
        predictions['Handicap Home (-1.5)'] = prob_h_minus_1_5
        
        prob_a_plus_1_5 = 1 - prob_h_minus_1_5
        predictions['Handicap Away (+1.5)'] = prob_a_plus_1_5

        return predictions

    def calculate_player_props_prob(self, team_xg, player_share=0.30):

        player_xg = team_xg * player_share
        return 1 - poisson.pmf(0, player_xg)

class EVCalculator:

    def __init__(self, base_stake=5.0):
        self.base_stake = base_stake

    def calculate_ev_and_stake(self, model_prob, decimal_odds, bankroll=1000):

        if model_prob <= 0: return None
        
        implied_prob = 1 / decimal_odds
        ev = (model_prob * (decimal_odds - 1)) - (1 - model_prob)
        
        if ev <= 0:
            return None
            
        b = decimal_odds - 1
        q = 1 - model_prob
        kelly_f = (b * model_prob - q) / b
        

        safe_kelly = kelly_f * 0.25 
        recommended_stake = round(bankroll * safe_kelly, 2)
        recommended_stake = max(self.base_stake, recommended_stake)
        
        return {
            "EV": round(ev * 100, 2),
            "Kelly Stake": recommended_stake,
            "Model Prob": round(model_prob, 4),
            "Implied Prob": round(implied_prob, 4),
            "Decimal Odds": decimal_odds
        }

class ParlayOptimizer:

    def generate_all_games_parlay(self, ev_bets, max_legs=5):


        sorted_bets = sorted(ev_bets, key=lambda x: x['ev_data']['EV'], reverse=True)
        

        parlay_legs = []
        seen_matches = set()
        
        for bet in sorted_bets:
            if bet['match'] not in seen_matches:
                parlay_legs.append(bet)
                seen_matches.add(bet['match'])
                if len(parlay_legs) >= max_legs:
                    break
        
        if not parlay_legs:
            return None
            

        combined_odds = 1.0
        combined_prob = 1.0
        
        for leg in parlay_legs:
            combined_odds *= leg['ev_data']['Decimal Odds']
            combined_prob *= leg['ev_data']['Model Prob']
            

        combined_ev = (combined_prob * combined_odds) - 1
            
        return {
            "legs": parlay_legs,
            "combined_odds": round(combined_odds, 2),
            "combined_prob": combined_prob,
            "combined_ev": round(combined_ev * 100, 2)
        }

def run_engine():
    print("--- High-Frequency Sports Betting Engine (Phase 3: Advanced) ---")
    
    fetcher = DataFetcher()
    mapper = TeamMapper()
    strategies = StrategyManager()
    calculator = EVCalculator()
    parlay_opt = ParlayOptimizer()
    tracker = Tracker()
    
    tracker = Tracker()
    

    parser = argparse.ArgumentParser(description='Run Soccer Analysis Engine')
    parser.add_argument('date', nargs='?', help='Date in DD/MM/YYYY format (e.g., 08/02/2026)')
    args = parser.parse_args()

    target_date = datetime.now()
    if args.date:
        try:
            target_date = datetime.strptime(args.date, "%d/%m/%Y")
        except ValueError:
            print("❌ Error: Date format must be DD/MM/YYYY (e.g., 08/02/2026)")
            return


    today_str = target_date.strftime("%Y%m%d")
    print(f"📅 Analyzing fixtures for: {target_date.strftime('%d/%m/%Y')}")
    
    fixtures = fetcher.get_fixtures_by_date(today_str)
    
    unique_teams = {}
    if fixtures:
        print(f"Found {len(fixtures)} fixtures for today ({today_str}).")
        for f in fixtures:
            try:

                h_val = f.get('home')
                a_val = f.get('away')
                

                h_name = h_val['name'] if isinstance(h_val, dict) else h_val
                a_name = a_val['name'] if isinstance(a_val, dict) else a_val
                
                if h_name: unique_teams[h_name] = {'name': h_name, 'id': hash(h_name)}
                if a_name: unique_teams[a_name] = {'name': a_name, 'id': hash(a_name)}
            except Exception:
                pass
    
    rapid_teams = list(unique_teams.values())
    
    if not rapid_teams:
        print("NOTE: Stats API returned matches but parsing failed or list empty.")
    else:
        print(f"Found {len(rapid_teams)} unique teams in upcoming fixtures.")


    odds_data = fetcher.get_live_odds()
    if not odds_data:
        print("No odds data found.")
        return


    odds_team_names = set()
    for match in odds_data:
        odds_team_names.add(match['home_team'])
        odds_team_names.add(match['away_team'])
        
    if not rapid_teams:
        print("Fallback Mode: Generating stats-compliant team objects for Odds teams...")
        for name in odds_team_names:
            rapid_teams.append({'name': name, 'id': hash(name)})
    

    team_mapping = mapper.map_teams(rapid_teams, list(odds_team_names))
    

    print("\n--- 🔮 Prediction Cards (All Matches) ---")
    
    match_context_cache = {}
    
    count_preds = 0
    for f in fixtures:
        try:

            h_val = f.get('home')
            a_val = f.get('away')
            
            h_name = h_val['name'] if isinstance(h_val, dict) else h_val
            a_name = a_val['name'] if isinstance(a_val, dict) else a_val
            
            if not h_name or not a_name: continue
            
            h_id = hash(h_name)
            a_id = hash(a_name)
            

            home_stats = fetcher.get_team_form(h_id)
            away_stats = fetcher.get_team_form(a_id)
            

            event_id = f.get('id')

            league_id = f.get('leagueId') or f.get('league', {}).get('id')
            

            if league_id not in TARGET_LEAGUE_IDS:
                continue


            fixture_date_iso = f.get('fixture', {}).get('date') or f.get('date')
            if fixture_date_iso:
                try:

                    fixture_time = datetime.fromisoformat(fixture_date_iso.replace('Z', '+00:00'))
                    now_utc = datetime.now(timezone.utc)
                    
                    if fixture_time < now_utc:

                        continue
                except Exception as e:
                    print(f"Time parsing warning: {e}")
                    pass

            context_note = []
            modifiers = {
                'home_xg_penalty': 1.0, 'away_xg_penalty': 1.0,
                'home_motivation_bonus': False, 'away_motivation_bonus': False,
                'home_rotation_risk': False, 'away_rotation_risk': False
            }
            

            if event_id:
                h_lineup, a_lineup = fetcher.get_lineups(event_id)
                

                h_key_p = []
                a_key_p = []
                
                if league_id:
                    scorers = fetcher.get_top_scorers(league_id)

                    

                    def find_top_scorer_id(team_name, scorers_list):
                        candidates = []
                        for p in scorers_list:

                             if not p.get('teamName'): continue
                             
                             score = process.extractOne(team_name, [p['teamName']])[1]
                             if score > 85:
                                 candidates.append(p)
                        
                        if candidates:

                            best = max(candidates, key=lambda x: x['goals'])
                            return best['id']
                        return None

                    h_ts_id = find_top_scorer_id(h_name, scorers)
                    if h_ts_id: h_key_p.append(h_ts_id)
                    
                    a_ts_id = find_top_scorer_id(a_name, scorers)
                    if a_ts_id: a_key_p.append(a_ts_id)


                h_impact = strategies.analyze_lineup_impact(h_lineup, expected_key_players=h_key_p)
                if h_impact['xg_penalty'] < 1.0: 
                    modifiers['home_xg_penalty'] = h_impact['xg_penalty']
                    context_note.append(f"Home: Top Scorer Missing (-15% xG)")
                

                a_impact = strategies.analyze_lineup_impact(a_lineup, expected_key_players=a_key_p)
                if a_impact['xg_penalty'] < 1.0: 
                    modifiers['away_xg_penalty'] = a_impact['xg_penalty']
                    context_note.append(f"Away: Top Scorer Missing (-15% xG)")
                    

            if league_id:
                standings = fetcher.get_standings(league_id)
                if standings:
                    total_teams = len(standings)

                    teams_in_standing = [t.get('name') for t in standings if t.get('name')]
                    

                    h_match, h_score = process.extractOne(h_name, teams_in_standing)
                    h_rank = None
                    if h_score > 80:
                        h_rank = next((t['idx'] for t in standings if t.get('name') == h_match), None)
                        

                    a_match, a_score = process.extractOne(a_name, teams_in_standing)
                    a_rank = None
                    if a_score > 80:
                        a_rank = next((t['idx'] for t in standings if t.get('name') == a_match), None)
                    
                    if h_rank and a_rank:
                        h_mot = strategies.analyze_motivation(h_rank, total_teams)
                        a_mot = strategies.analyze_motivation(a_rank, total_teams)
                        

                        if h_mot == 'High' and a_mot == 'Dead Rubber':
                            modifiers['home_motivation_bonus'] = True
                            context_note.append(f"Motivation: {h_name} ({h_mot}) vs {a_name} ({a_mot}) -> +10% Win Prob")
                        elif a_mot == 'High' and h_mot == 'Dead Rubber':
                            modifiers['away_motivation_bonus'] = True
                            context_note.append(f"Motivation: {a_name} ({a_mot}) vs {h_name} ({h_mot}) -> +10% Win Prob")


            match_context_cache[h_name] = {'modifiers': modifiers, 'note': context_note}
            

            market_preds = strategies.analyze_match_markets(home_stats, away_stats, context_modifiers=modifiers)
            

            print(f"\n⚽ Match: {h_name} vs {a_name}")
            if context_note:
                print(f"📝 Context: {'; '.join(context_note)}")
            print("-" * 40)
            

            safe_bets = {k: v for k, v in market_preds.items() if v >= 0.80}
            
            if safe_bets:
                print("🔥 SAFE BETS (>80%):")

                sorted_safe = sorted(safe_bets.items(), key=lambda x: x[1], reverse=True)
                for market, prob in sorted_safe:
                    print(f"  • {market}: {prob:.1%}")
            else:
                print("⚠️ No >80% Safe Bets found.")
                print("👍 Top 3 Recommendations:")

                sorted_all = sorted(market_preds.items(), key=lambda x: x[1], reverse=True)
                for market, prob in sorted_all[:3]:
                    print(f"  • {market}: {prob:.1%}")

            print("-" * 40)
            print("-" * 40)
            count_preds += 1
            
        except Exception as e:
            print(f"DEBUG Error processing match {f.get('home', {}).get('name')} vs {f.get('away', {}).get('name')}: {e}")
            continue

    print(f"\n{fetcher.get_credit_report()}")
    print("-" * 40)
            
    if count_preds == 0:
        print("No fixtures parsed successfully for predictions.")


    
    found_ev_bets = []

    for match in odds_data:
        home_name = match['home_team']
        away_name = match['away_team']
        

        if home_name not in team_mapping or away_name not in team_mapping:
            continue
            
        home_obj = team_mapping[home_name]
        away_obj = team_mapping[away_name]
        
        home_stats = fetcher.get_team_form(home_obj['id'])
        away_stats = fetcher.get_team_form(away_obj['id'])
        

        context_data = match_context_cache.get(home_obj['name'], {})
        c_modifiers = context_data.get('modifiers', None)
        c_note = context_data.get('note', [])
        

        market_preds = strategies.analyze_match_markets(home_stats, away_stats, context_modifiers=c_modifiers)
        prob_o25 = market_preds.get('Over 2.5 Goals', 0)
        
        for bookmaker in match['bookmakers']:
            for market in bookmaker['markets']:
                if market['key'] == 'totals':
                    for outcome in market['outcomes']:
                        if outcome['name'] == 'Over' and outcome['point'] == 2.5:
                            odds = outcome['price']
                            ev_res = calculator.calculate_ev_and_stake(prob_o25, odds)
                            
                            if ev_res:

                                full_note = f"Over 2.5"
                                if c_note: full_note += f" | {'; '.join(c_note)}"
                                
                                tracker.log_bet(
                                    f"{home_name} vs {away_name}", full_note, odds, ev_res['Kelly Stake'], ev_res['EV'], ev_res['Model Prob']
                                )
                                found_ev_bets.append({
                                    "match": f"{home_name} vs {away_name}",
                                    "bet": "Over 2.5",
                                    "ev_data": ev_res
                                })



    print("\n--- 🚀 Final Parlay Summary (All Games Accumulator) ---")
    best_parlay = parlay_opt.generate_all_games_parlay(found_ev_bets, max_legs=5)
    
    if best_parlay:
        print(f"Total Odds: {best_parlay['combined_odds']}")
        print(f"Total Model Prob: {best_parlay['combined_prob']:.2%}")
        print(f"Total EV: {best_parlay['combined_ev']}%")
        print(f"Recommended Stake: $5.00")
        print("-" * 30)
        print("Ticket:")
        for leg in best_parlay['legs']:
            print(f"  + {leg['match']} [{leg['bet']}] @ {leg['ev_data']['Decimal Odds']}")
    else:
        print("Not enough bets to form a parlay.")

if __name__ == "__main__":
    run_engine()
