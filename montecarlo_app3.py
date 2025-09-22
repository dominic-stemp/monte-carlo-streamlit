import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

# -----------------------------------
# App Layout
# -----------------------------------
st.set_page_config(layout="wide")
st.title("📊 Monte Carlo Simulation: Contributions & Withdrawals")

years = 50
n_sims = 10000

# -----------------------------------
# Inputs
# -----------------------------------
with st.expander("⚙️ General Inputs", expanded=True):
    col1, col2, col3 = st.columns(3)
    with col1:
        opening_balance = st.number_input("Opening Balance (R)", value=0, step=1000)
        inflation = st.number_input("Inflation (%)", value=4.0, step=0.5) / 100
    with col2:
        mean_return = st.number_input("Mean Return (%)", value=9.19, step=0.1) / 100
        target_value = st.number_input("Target Investment Value (R)", value=500000, step=10000)
    with col3:
        volatility = st.number_input("Volatility (%)", value=10.46, step=0.1) / 100

with st.expander("📈 Contribution Phase", expanded=True):
    col1, col2 = st.columns(2)
    with col1:
        annual_contribution = st.number_input("Annual Contribution (R)", value=25000, step=1000)
        contrib_start = st.number_input("Contribution Start Year", value=1, min_value=0, max_value=years)
    with col2:
        contrib_escalation = st.number_input("Contribution Escalation (%)", value=5.0, step=0.5) / 100
        contrib_end = st.number_input("Contribution End Year", value=years, min_value=0, max_value=years)

with st.expander("💸 Withdrawal Phase", expanded=False):
    col1, col2 = st.columns(2)
    with col1:
        annual_withdrawal = st.number_input("Annual Withdrawal (R)", value=0, step=1000)
        withdraw_start = st.number_input("Withdrawal Start Year", value=0, min_value=0, max_value=years)
    with col2:
        withdraw_end = st.number_input("Withdrawal End Year", value=0, min_value=0, max_value=years)

# -----------------------------------
# Monte Carlo Simulation
# -----------------------------------
rand_returns = np.random.normal(mean_return, volatility, (n_sims, years))
portfolios = np.zeros((n_sims, years))

for y in range(years):
    # Contributions
    if contrib_start <= y+1 <= contrib_end:
        years_contributing = (y+1) - contrib_start + 1
        contrib = annual_contribution * ((1 + contrib_escalation) ** (years_contributing - 1))
    else:
        contrib = 0
    
    # Withdrawals
    if withdraw_start <= y+1 <= withdraw_end:
        withdraw = annual_withdrawal
    else:
        withdraw = 0

    # Portfolio update
    if y == 0:
        portfolios[:, y] = opening_balance * (1 + rand_returns[:, y]) + contrib - withdraw
    else:
        portfolios[:, y] = portfolios[:, y-1] * (1 + rand_returns[:, y]) + contrib - withdraw

# -----------------------------------
# Targets & Success Probability
# -----------------------------------
targets = [target_value * ((1 + inflation) ** y) for y in range(years)]
success_probs = [(portfolios[:, y] >= targets[y]).mean() * 100 for y in range(years)]

# -----------------------------------
# Layout: Graph + Probability
# -----------------------------------
col_chart, col_prob = st.columns([1, 1])

with col_chart:
    fig, ax = plt.subplots(figsize=(2, 1.5), dpi=100)  # ⬅️ bump DPI for sharpness
    ax.plot(range(1, years+1), success_probs, 
            label="% Success", color="navy", linewidth=1.2)

    ax.set_xlabel("Years", fontsize=5)
    ax.set_ylabel("Success Probability (%)", fontsize=5)
    ax.set_title("Probability of Reaching Target", fontsize=6, fontweight="bold")
    ax.set_ylim(0, 105)
    ax.tick_params(axis='both', labelsize=5)
  

    st.pyplot(fig)




with col_prob:
    st.metric("Success Probability at Year 50", f"{success_probs[-1]:.1f}%")


