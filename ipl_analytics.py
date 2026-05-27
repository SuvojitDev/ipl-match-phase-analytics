import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set visual theme for professional charts
sns.set_theme(style="whitegrid")

# 1. Load the dataset
df = pd.read_csv('att_0_1778303821_c3a907.csv')

# Clean rows where winner or toss_winner is missing to avoid blank strings
df = df.dropna(subset=['winner', 'toss_winner'])

# 2. Extract match-level records cleanly
matches = df.drop_duplicates(subset=['match_id']).copy()
matches['toss_winner'] = matches['toss_winner'].astype(str).str.strip()
matches['winner'] = matches['winner'].astype(str).str.strip()
matches['toss_match_winner'] = matches['toss_winner'] == matches['winner']

total_matches = matches.shape[0]
toss_and_match_winners = matches[matches['toss_match_winner'] == True].shape[0]
toss_win_rate = (toss_and_match_winners / total_matches) * 100
toss_loss_rate = 100 - toss_win_rate

print("=== QUESTION 1: TOSS WIN VS MATCH WIN ===")
print(f"Total valid matches analyzed: {total_matches}")
print(f"Win rate of teams that WON the toss: {toss_win_rate:.2f}%")
print(f"Win rate of teams that LOST the toss: {toss_loss_rate:.2f}%\n")

# --- GENERATE CHART 1 ---
categories = ['Toss Winners', 'Toss Losers']
rates = [toss_win_rate, toss_loss_rate]

fig1, ax1 = plt.subplots(figsize=(6, 5))
bars = ax1.bar(categories, rates, color=['#1f77b4', '#aec7e8'], width=0.5)
ax1.set_ylabel('Win Rate (%)', fontsize=12, fontweight='bold')
ax1.set_title('IPL Match Win Rate: Toss Winners vs Toss Losers', fontsize=14, fontweight='bold', pad=15)
ax1.set_ylim(0, 100)

for bar in bars:
    yval = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2, yval + 2, f"{yval:.2f}%", ha='center', va='bottom', fontsize=11, fontweight='bold')

plt.tight_layout()
fig1.savefig('chart1_toss_win_rate.png', dpi=300)
plt.close(fig1)


# === QUESTION 2: PHASE BREAKDOWN ===
def get_phase(over):
    if over < 6: 
        return '1. Powerplay (Overs 1-6)'
    elif over < 15: 
        return '2. Middle Overs (Overs 7-15)'
    else: 
        return '3. Death Overs (Overs 16-20)'

df['phase'] = df['over'].apply(get_phase)

# Calculate total runs per match, per team, per phase
phase_runs = df.groupby(['match_id', 'batting_team', 'phase'])['runs_total'].sum().reset_index()
match_winners = matches[['match_id', 'winner']].copy()
phase_runs = phase_runs.merge(match_winners, on='match_id')

phase_runs['batting_team'] = phase_runs['batting_team'].astype(str).str.strip()
phase_runs['winner'] = phase_runs['winner'].astype(str).str.strip()
phase_runs['is_winner'] = phase_runs['batting_team'] == phase_runs['winner']

avg_phase_runs = phase_runs.groupby(['is_winner', 'phase'])['runs_total'].mean().reset_index()

print("=== QUESTION 2: AVERAGE RUNS PER PHASE ===")
for index, row in avg_phase_runs.iterrows():
    status = "Winning Teams" if row['is_winner'] else "Losing Teams"
    print(f"{status} | {row['phase']} : {row['runs_total']:.2f} runs")
print("\n")

# --- GENERATE CHART 2 ---
data_phase_plot = pd.DataFrame({
    'Phase': ['Powerplay', 'Middle Overs', 'Death Overs', 'Powerplay', 'Middle Overs', 'Death Overs'],
    'Team Status': ['Losing Teams', 'Losing Teams', 'Losing Teams', 'Winning Teams', 'Winning Teams', 'Winning Teams'],
    'Average Runs': [
        avg_phase_runs.iloc[0]['runs_total'], avg_phase_runs.iloc[1]['runs_total'], avg_phase_runs.iloc[2]['runs_total'],
        avg_phase_runs.iloc[3]['runs_total'], avg_phase_runs.iloc[4]['runs_total'], avg_phase_runs.iloc[5]['runs_total']
    ]
})

fig2, ax2 = plt.subplots(figsize=(8, 5))
sns.barplot(data=data_phase_plot, x='Phase', y='Average Runs', hue='Team Status', palette=['#ff7f0e', '#2ca02c'], ax=ax2)
ax2.set_ylabel('Average Runs Scored', fontsize=12, fontweight='bold')
ax2.set_xlabel('Match Phase', fontsize=12, fontweight='bold')
ax2.set_title('Average Runs per Phase: Winning vs Losing Teams', fontsize=14, fontweight='bold', pad=15)
ax2.set_ylim(0, 90)

for p in ax2.patches:
    height = p.get_height()
    if height > 0:
        ax2.text(p.get_x() + p.get_width()/2., height + 1.5, f"{height:.1f}", ha="center", va="bottom", fontsize=10, fontweight='bold')

plt.tight_layout()
fig2.savefig('chart2_phase_runs.png', dpi=300)
plt.close(fig2)


# === QUESTION 3: TOP 5 PERFORMERS (LAST 5 SEASONS) ===
df['season_str'] = df['season'].astype(str).str.strip()
all_seasons = sorted(df['season_str'].unique())
latest_5_seasons = all_seasons[-5:]  # Safely grabs ['2022', '2023', '2024', '2025', '2026']

df_recent = df[df['season_str'].isin(latest_5_seasons)]

top_batters = df_recent.groupby('batter')['runs_batter'].sum().sort_values(ascending=False).head(5)

valid_wickets = ['caught', 'bowled', 'lbw', 'stumped', 'caught and bowled', 'hit wicket']
bowler_wickets = df_recent[df_recent['wicket_kind'].isin(valid_wickets)]
top_bowlers = bowler_wickets.groupby('bowler').size().sort_values(ascending=False).head(5)

print(f"=== QUESTION 3: TOP 5 PERFORMANCE (Seasons: {latest_5_seasons}) ===")
print("\n--- TOP 5 BATTERS (TOTAL RUNS) ---")
print(top_batters.to_string())

print("\n--- TOP 5 BOWLERS (TOTAL WICKETS) ---")
print(top_bowlers.to_string())
print("\nCharts saved as 'chart1_toss_win_rate.png' and 'chart2_phase_runs.png'")