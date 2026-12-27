import streamlit as st
import numpy as np
import pandas as pd
from fpdf import FPDF
from datetime import datetime

st.set_page_config(page_title="Enterprise Crisis & Financial Digital Twin", page_icon="🌐", layout="wide")

def run_monte_carlo_twin(rev, margin_pct, cash_reserves, shock_type, shock_severity, simulations=1000):
    np.random.seed(42)
    months = 12
    monthly_rev = rev / 12.0
    monthly_cost = monthly_rev * (1 - margin_pct / 100.0)

    rev_drop = (shock_severity / 100.0) * (0.65 if shock_type == "Supply Chain & Currency Crash" else 0.45)
    cost_spike = (shock_severity / 100.0) * (0.40 if shock_type == "Supply Chain & Currency Crash" else 0.55)

    trajectories = np.zeros((simulations, months + 1))
    trajectories[:, 0] = cash_reserves

    for s in range(simulations):
        cash = cash_reserves
        for m in range(1, months + 1):
            volatility = np.random.normal(1.0, 0.12)
            shock_factor = 1.0 - (rev_drop * np.exp(-0.15 * (m - 1)))
            inflated_cost = monthly_cost * (1.0 + cost_spike * np.exp(-0.12 * (m - 1)))
            net_flow = (monthly_rev * volatility * shock_factor) - inflated_cost
            cash += net_flow
            trajectories[s, m] = cash

    survived = np.sum(trajectories[:, -1] > 0)
    survival_prob = round((survived / simulations) * 100, 1)
    median_cash = np.median(trajectories, axis=0)
    worst_case = np.percentile(trajectories, 5, axis=0)
    best_case = np.percentile(trajectories, 95, axis=0)

    strategies = []
    if survival_prob < 60:
        strategies.append(f"CRITICAL ALERT ({survival_prob}% Survival): Immediate 18% OpEx freeze & supplier renegotiation required to prevent liquidity crunch in Month 4.")
        strategies.append("Activate dynamic FX hedging and shift 30% inventory procurement to local backup vendors.")
    elif survival_prob < 85:
        strategies.append(f"MODERATE RISK ({survival_prob}% Survival): Maintain 3-month emergency liquidity buffer and optimize high-margin product lines (+6% net margin target).")
        strategies.append("Deploy automated cash-flow early warning triggers if monthly revenue dips below 15%.")
    else:
        strategies.append(f"RESILIENT ARCHITECTURE ({survival_prob}% Survival): Enterprise withstands '{shock_type}' shock. Deploy surplus cash into competitor market-share acquisition.")

    return trajectories, median_cash, worst_case, best_case, survival_prob, strategies

def export_twin_dossier(company, shock_type, severity, survival_prob, end_median, strategies):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    pdf.cell(0, 14, "ENTERPRISE DIGITAL TWIN & CRISIS SIMULATION DOSSIER", ln=True, align="C")
    pdf.ln(5)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 8, f"Simulated Enterprise: {company}", ln=True)
    pdf.cell(0, 8, f"Simulation Engine: 1,000-Run Monte Carlo Stochastic Model (12-Month Horizon)", ln=True)
    pdf.cell(0, 8, f"Black Swan Scenario: {shock_type} (Severity: {severity}%)", ln=True)
    pdf.cell(0, 8, f"Computed Enterprise Survival Probability: {survival_prob}%", ln=True)
    pdf.cell(0, 8, f"Projected 12-Month Median Cash Position: ${end_median:,.0f}", ln=True)
    pdf.ln(8)

    pdf.set_font("Arial", "B", 13)
    pdf.cell(0, 10, "Autonomous AI Mitigation & Hedging Directives:", ln=True)
    pdf.set_font("Arial", "", 10)
    for st_item in strategies:
        line = f"-> {st_item}".encode("latin-1", "replace").decode("latin-1")
        pdf.multi_cell(0, 7, line)
    pdf.ln(10)
    pdf.set_font("Arial", "I", 9)
    pdf.cell(0, 10, "Engineered by Hania Aiman | Predictive Digital Twin & Stochastic Risk Lab", ln=True, align="C")
    return pdf.output(dest="S").encode("latin-1", "replace")

st.title("🌐 Global Crisis & Financial Enterprise Digital Twin")
st.caption("1,000-Scenario Monte Carlo Stochastic Simulator • Black Swan Stress-Testing • Autonomous AI Mitigation")

with st.sidebar:
    st.header("⚙️ Enterprise Twin Parameters")
    comp_name = st.text_input("Enterprise Name:", value="Apex Global Tech")
    annual_rev = st.number_input("Annual Revenue ($):", min_value=50000, max_value=50000000, value=1200000, step=50000)
    net_margin = st.slider("Baseline Profit Margin (%):", 5, 50, 18)
    cash_res = st.number_input("Cash Reserves ($):", min_value=10000, max_value=10000000, value=180000, step=10000)
    st.divider()
    st.header("🌪️ Black Swan Shock")
    shock_scenario = st.selectbox("Crisis Scenario:", [
        "Supply Chain & Currency Crash",
        "Major Cyber Ransomware & Downtime",
        "Global Demand & Inflation Shock"
    ])
    severity = st.slider("Shock Intensity (%):", 10, 90, 55)

if st.button("🚀 Run 1,000-Scenario Digital Twin Simulation", type="primary"):
    traj, med, worst, best, surv_prob, strats = run_monte_carlo_twin(
        annual_rev, net_margin, cash_res, shock_scenario, severity
    )
    st.divider()

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Monte Carlo Runs", "1,000 Futures")
    m2.metric("Survival Probability", f"{surv_prob}%", delta="Resilient" if surv_prob >= 75 else "High Risk")
    m3.metric("12-Mo Median Cash", f"${med[-1]:,.0f}")
    m4.metric("Worst-Case (5th %ile)", f"${worst[-1]:,.0f}")

    c1, c2 = st.columns([1.4, 1])
    with c1:
        st.subheader("📈 12-Month Stochastic Cash-Flow Trajectories ($)")
        chart_df = pd.DataFrame({
            "Best Case (95th %ile)": best,
            "Median Trajectory": med,
            "Worst Case (5th %ile)": worst
        }, index=[f"M{i}" for i in range(13)])
        st.line_chart(chart_df)

    with c2:
        st.subheader("🧠 Autonomous AI Hedging Strategy")
        for s in strats:
            if surv_prob < 60:
                st.error(s)
            elif surv_prob < 85:
                st.warning(s)
            else:
                st.success(s)

        dossier_pdf = export_twin_dossier(comp_name, shock_scenario, severity, surv_prob, med[-1], strats)
        st.download_button(
            label="📄 Export Boardroom Crisis Dossier (PDF)",
            data=dossier_pdf,
            file_name=f"DigitalTwin_Dossier_{comp_name.replace(' ', '_')}.pdf",
            mime="application/pdf"
        )
