import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="FinAnalyzer", page_icon="📊", layout="wide"
)

def get_blank_bs(years):
    rows = [
        "Total Assets", "Current Assets", "Inventory",
        "Cash and Cash Equivalents", "Accounts Receivable",
        "Total Liabilities", "Current Liabilities",
        "Total Equity", "Retained Earnings"
    ]
    return pd.DataFrame({
        years[0]: [0.0] * 9,
        years[1]: [0.0] * 9,
        years[2]: [0.0] * 9
    }, index=rows)

def get_blank_is(years):
    rows = [
        "Revenue", "Cost of Sales",
        "Operating Profit (EBIT / PBIT)", "Net Profit",
        "Credit Sales (Optional - 0 uses Revenue)"
    ]
    return pd.DataFrame({
        years[0]: [0.0] * 5,
        years[1]: [0.0] * 5,
        years[2]: [0.0] * 5
    }, index=rows)

if "company" not in st.session_state:
    st.session_state.company = {
        "name": "",
        "industry": "",
        "currency": "EUR (€)",
        "years": ["Year 1", "Year 2", "Year 3"]
    }

bs_idx = st.session_state.get("bs_data", pd.DataFrame()).index
if "bs_data" not in st.session_state or "Retained Earnings" not in bs_idx:
    st.session_state.bs_data = get_blank_bs(
        st.session_state.company["years"]
    )

is_idx = st.session_state.get("is_data", pd.DataFrame()).index
if "is_data" not in st.session_state or (
    "Operating Profit (EBIT / PBIT)" not in is_idx
):
    st.session_state.is_data = get_blank_is(
        st.session_state.company["years"]
    )

def safe_div(num, den, decimals=2):
    if num is None or den is None or den == 0:
        return None
    return round(num / den, decimals)

def calculate_ratios(bs, inc, years):
    results = {}
    z_details = {}

    for i, y in enumerate(years):
        ca = bs.loc["Current Assets", y]
        inv = bs.loc["Inventory", y]
        cl = bs.loc["Current Liabilities", y]
        tl = bs.loc["Total Liabilities", y]
        ta = bs.loc["Total Assets", y]
        te = bs.loc["Total Equity", y]
        re = bs.loc["Retained Earnings", y]

        rev = inc.loc["Revenue", y]
        cos = inc.loc["Cost of Sales", y]
        pbit = inc.loc["Operating Profit (EBIT / PBIT)", y]
        np = inc.loc["Net Profit", y]
        cred = inc.loc["Credit Sales (Optional - 0 uses Revenue)", y]
        rec_sales = cred if cred and cred > 0 else rev

        curr_ratio = safe_div(ca, cl)
        quick_ratio = safe_div(ca - inv, cl)
        debt_ratio = safe_div(tl , ta)
        equity_ratio = safe_div(te , ta)
        net_margin = safe_div(np * 100, rev)
        roa = safe_div(np * 100, ta)

        if i == 0:
            inv_turn = None
            rec_turn = None
        else:
            py = years[i - 1]
            avg_inv = (bs.loc["Inventory", py] + inv) / 2
            avg_rec = (
                bs.loc["Accounts Receivable", py]
                + bs.loc["Accounts Receivable", y]
            ) / 2

            inv_turn = safe_div(cos, avg_inv)
            rec_turn = safe_div(rec_sales, avg_rec)

        if ta and ta != 0 and tl and tl != 0:
            t1 = (ca - cl) / ta
            t2 = re / ta
            t3 = pbit / ta
            t4 = te / tl
            t5 = rev / ta
            z_val = round(
                (0.717 * t1) + (0.847 * t2) + (3.107 * t3)
                + (0.42 * t4) + (0.998 * t5), 2
            )
            z_details[y] = {
                "T1 (WC / Total Assets)": round(t1, 3),
                "T2 (Retained Earnings / Total Assets)": round(t2, 3),
                "T3 (PBIT / Total Assets)": round(t3, 3),
                "T4 (Book Equity / Total Liabilities)": round(t4, 3),
                "T5 (Sales / Total Assets)": round(t5, 3),
                "Altman Z-Score": z_val
            }
        else:
            z_val = None
            z_details[y] = None

        results[y] = {
            "Current Ratio": curr_ratio,
            "Quick Ratio": quick_ratio,
            "Debt Ratio": debt_ratio,
            "Equity to Asset Ratio": equity_ratio,
            "ROA (%)": roa,
            "Net Profit Margin (%)": net_margin,
            "Inventory Turnover": inv_turn,
            "Receivables Turnover": rec_turn,
            "Altman Z-Score": z_val
        }

    return pd.DataFrame(results), z_details

st.sidebar.title("📊 FinAnalyzer")
section = st.sidebar.radio(
    "Navigate Sections:",
    [
        "1. Home",
        "2. Company Information",
        "3. Balance Sheet",
        "4. Income Statement",
        "5. Financial Ratios",
        "6. Financial Dashboard",
        "7. Financial Assessment"
    ]
)

st.sidebar.divider()
st.sidebar.subheader("Load Demo Scenarios")

if st.sidebar.button("Good Running Company", use_container_width=True):
    st.session_state.company = {
        "name": "Baltic Tech Solutions Ltd.",
        "industry": "IT Hardware & Services",
        "currency": "EUR (€)",
        "years": ["2023", "2024", "2025"]
    }
    st.session_state.bs_data = pd.DataFrame({
        "2023": [
            500000.0, 220000.0, 60000.0, 75000.0,
            85000.0, 260000.0, 120000.0, 240000.0, 140000.0
        ],
        "2024": [
            580000.0, 265000.0, 65000.0, 95000.0,
            105000.0, 275000.0, 125000.0, 305000.0, 205000.0
        ],
        "2025": [
            670000.0, 320000.0, 70000.0, 130000.0,
            120000.0, 280000.0, 130000.0, 390000.0, 290000.0
        ]
    }, index=st.session_state.bs_data.index)
    st.session_state.is_data = pd.DataFrame({
        "2023": [600000.0, 360000.0, 85000.0, 62000.0, 0.0],
        "2024": [720000.0, 415000.0, 115000.0, 86000.0, 0.0],
        "2025": [850000.0, 475000.0, 148000.0, 112000.0, 0.0]
    }, index=st.session_state.is_data.index)
    st.rerun()

if st.sidebar.button("Practical Assignment", use_container_width=True):
    st.session_state.company = {
        "name": "Practical Assignment Company",
        "industry": "Case Study (EUR '000)",
        "currency": "EUR (€)",
        "years": ["2017", "2018", "2019"]
    }
    st.session_state.bs_data = pd.DataFrame({
        "2017": [
            247.2, 42.7, 21.7, 0.8, 14.5,
            16.8, 16.8, 230.4, 30.6
        ],
        "2018": [
            329.9, 131.1, 48.8, 17.3, 58.9,
            57.5, 57.5, 272.4, 110.9
        ],
        "2019": [
            629.0, 277.0, 74.8, 7.4, 187.9,
            235.2, 235.2, 393.8, 237.7
        ]
    }, index=st.session_state.bs_data.index)
    st.session_state.is_data = pd.DataFrame({
        "2017": [125.7, 82.4, 36.3, 30.6, 0.0],
        "2018": [278.4, 168.3, 88.5, 80.3, 0.0],
        "2019": [423.3, 249.6, 146.8, 126.8, 0.0]
    }, index=st.session_state.is_data.index)
    st.rerun()

if st.sidebar.button("Worst Scenario", use_container_width=True):
    st.session_state.company = {
        "name": "Distressed Retail Co.",
        "industry": "Retail & Wholesale",
        "currency": "EUR (€)",
        "years": ["2023", "2024", "2025"]
    }
    st.session_state.bs_data = pd.DataFrame({
        "2023": [
            400000.0, 140000.0, 80000.0, 20000.0,
            40000.0, 280000.0, 150000.0, 120000.0, 10000.0
        ],
        "2024": [
            360000.0, 110000.0, 75000.0, 10000.0,
            25000.0, 310000.0, 190000.0, 50000.0, -45000.0
        ],
        "2025": [
            320000.0, 85000.0, 65000.0, 5000.0,
            15000.0, 340000.0, 220000.0, -20000.0, -110000.0
        ]
    }, index=st.session_state.bs_data.index)
    st.session_state.is_data = pd.DataFrame({
        "2023": [420000.0, 360000.0, -15000.0, -28000.0, 0.0],
        "2024": [330000.0, 305000.0, -42000.0, -55000.0, 0.0],
        "2025": [250000.0, 240000.0, -58000.0, -70000.0, 0.0]
    }, index=st.session_state.is_data.index)
    st.rerun()

st.sidebar.divider()
if st.sidebar.button("Clear All Data", use_container_width=True):
    st.session_state.company = {
        "name": "", "industry": "", "currency": "EUR (€)",
        "years": ["Year 1", "Year 2", "Year 3"]
    }
    st.session_state.bs_data = get_blank_bs(
        st.session_state.company["years"]
    )
    st.session_state.is_data = get_blank_is(
        st.session_state.company["years"]
    )
    st.rerun()

years = st.session_state.company["years"]
curr_label = st.session_state.company["currency"]
c_name = st.session_state.company["name"]
company_title = c_name if c_name else "Unnamed Company"
ratios_df, z_details = calculate_ratios(
    st.session_state.bs_data, st.session_state.is_data, years
)

if section == "1. Home":
    st.title("Welcome to FinAnalyzer")
    st.subheader("Automated Financial Health & Bankruptcy Risk Tool")
    st.write(
        "FinAnalyzer evaluates a company's financial health across "
        "three financial years using Balance Sheet and Income "
        "Statement data. It calculates 8 core ratios plus the "
        "Altman Z-Score bankruptcy risk model."
    )
    col1, col2, col3, col4 = st.columns(4)
    col1.info("**Liquidity**\n\nCurrent & Quick Ratio")
    col2.info("**Solvency**\n\nDebt & Equity Ratio")
    col3.info("**Profitability**\n\nROA & Net Profit Margin")
    col4.info("**Efficiency & Risk**\n\nTurnovers & Altman Z-Score")
    st.info(
        "Enter company info in Section 2 and figures in Sections 3-4, "
        "or click a Demo Scenario button in the sidebar."
    )

elif section == "2. Company Information":
    st.header("Company Information")
    with st.form("company_form"):
        name = st.text_input("Company Name", c_name)
        industry = st.text_input(
            "Industry / Sector", st.session_state.company["industry"]
        )
        currency = st.selectbox(
            "Reporting Currency",
            ["EUR (€)", "USD ($)", "GBP (£)", "LKR (Rs)"]
        )
        c1, c2, c3 = st.columns(3)
        y1 = c1.text_input("Year 1 Label", years[0])
        y2 = c2.text_input("Year 2 Label", years[1])
        y3 = c3.text_input("Year 3 Label", years[2])

        if st.form_submit_button("Save Company Details"):
            new_years = [y1, y2, y3]
            st.session_state.company.update({
                "name": name, "industry": industry,
                "currency": currency, "years": new_years
            })
            st.session_state.bs_data.columns = new_years
            st.session_state.is_data.columns = new_years
            st.success("Company details updated!")

elif section == "3. Balance Sheet":
    st.header("Balance Sheet — " + company_title)
    st.write("Enter figures in **" + curr_label + "**:")
    edited_bs = st.data_editor(
        st.session_state.bs_data, use_container_width=True
    )
    if st.button("Save Balance Sheet"):
        st.session_state.bs_data = edited_bs
        st.success("Balance Sheet saved!")

elif section == "4. Income Statement":
    st.header("Income Statement — " + company_title)
    st.write("Enter figures in **" + curr_label + "**:")
    edited_is = st.data_editor(
        st.session_state.is_data, use_container_width=True
    )
    if st.button("Save Income Statement"):
        st.session_state.is_data = edited_is
        st.success("Income Statement saved!")

elif section == "5. Financial Ratios":
    st.header("Calculated Financial Ratios — " + company_title)
    display_df = ratios_df.copy().astype(object)
    for row_name in ["ROA (%)", "Net Profit Margin (%)"]:
        if row_name in display_df.index:
            display_df.loc[row_name] = [
                f"{v:.2f}%" if pd.notna(v) else "N/A"
                for v in ratios_df.loc[row_name]
            ]
    display_df = display_df.fillna("N/A")
    st.dataframe(display_df, use_container_width=True)
    st.caption(
        "Turnovers require prior-year balances (N/A in Year 1). "
        "ROA uses year-end Total Assets. "
        "Z = 0.717*T1 + 0.847*T2 + 3.107*T3 + 0.42*T4 + 0.998*T5."
    )

elif section == "6. Financial Dashboard":
    st.header("Financial Dashboard — " + company_title)
    if ratios_df.isna().all().all():
        st.warning("No data entered yet. Fill Sections 3 & 4 first.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Liquidity Ratios")
            st.bar_chart(
                ratios_df.loc[["Current Ratio", "Quick Ratio"]].T,
                stack=False
            )
            st.subheader("Profitability Trends (%)")
            st.line_chart(
                ratios_df.loc[["ROA (%)", "Net Profit Margin (%)"]].T
            )
        with col2:
            st.subheader("Capital Structure")
            st.bar_chart(
                ratios_df.loc[["Debt Ratio", "Equity to Asset Ratio"]].T
            )
            st.subheader("Altman Z-Score Trend")
            st.line_chart(ratios_df.loc[["Altman Z-Score"]].T)

elif section == "7. Financial Assessment":
    st.header("Automated Financial Assessment — " + company_title)
    ly = years[2]

    curr = ratios_df.loc["Current Ratio", ly]
    st.subheader("1. Liquidity")
    if curr is None:
        st.info("Awaiting Year 3 Current Assets & Liabilities.")
    elif curr >= 1.5:
        st.success(
            "**Strong Liquidity (Current Ratio: " + str(curr)
            + "):** Comfortably covers short-term liabilities."
        )
    elif curr >= 1.0:
        st.warning(
            "**Adequate Liquidity (Current Ratio: " + str(curr)
            + "):** Covers obligations, though buffer is tight."
        )
    else:
        st.error(
            "**Liquidity Risk (Current Ratio: " + str(curr)
            + "):** Short-term liabilities exceed current assets."
        )

    debt = ratios_df.loc["Debt Ratio", ly]
    st.subheader("2. Solvency")
    if debt is None:
        st.info("Awaiting Year 3 Total Liabilities & Assets.")
    elif debt <= 0.50:
        st.success(
            "**Conservative Debt (Debt Ratio: " + str(debt)
            + "):** Over half of assets are equity-financed."
        )
    else:
        st.warning(
            "**High Leverage (Debt Ratio: " + str(debt)
            + "):** Over 0.50 of assets are debt-financed."
        )

    npm_l = ratios_df.loc["Net Profit Margin (%)", ly]
    npm_f = ratios_df.loc["Net Profit Margin (%)", years[0]]
    st.subheader("3. Profitability")
    if npm_l is None or npm_f is None:
        st.info("Awaiting Revenue & Net Profit across all years.")
    elif npm_l > npm_f:
        st.success(
            "**Improving Margin (" + str(npm_l)
            + "%):** Up from " + str(npm_f) + "% in " + years[0] + "."
        )
    else:
        st.warning(
            "**Declining Margin (" + str(npm_l)
            + "%):** Down from " + str(npm_f) + "% in " + years[0] + "."
        )

    inv_t = ratios_df.loc["Inventory Turnover", ly]
    rec_t = ratios_df.loc["Receivables Turnover", ly]
    st.subheader("4. Efficiency")
    if inv_t is None or rec_t is None:
        st.info("Awaiting Year 2 & 3 turnover inputs.")
    else:
        st.info(
            "**Turnover (" + ly + "):** Inventory turned **"
            + str(inv_t) + "x**, receivables collected **"
            + str(rec_t) + "x**."
        )

    st.subheader("5. Bankruptcy Risk (Altman Z-Score)")
    z_val = ratios_df.loc["Altman Z-Score", ly]
    if z_val is None:
        st.info("Awaiting Year 3 Assets & Liabilities for Z-Score.")
    else:
        if z_val > 2.90:
            st.success(
                "**Safe Zone (Z-Score: " + str(z_val)
                + "):** Low risk of financial distress."
            )
        elif z_val >= 1.23:
            st.warning(
                "**Grey Zone (Z-Score: " + str(z_val)
                + "):** Moderate risk; warrants monitoring."
            )
        else:
            st.error(
                "**Distress Zone (Z-Score: " + str(z_val)
                + "):** High statistical risk of distress."
            )

        with st.expander("View " + ly + " Z-Score Breakdown (T1–T5)"):
            z_df = pd.DataFrame.from_dict(
                z_details[ly], orient="index", columns=["Value"]
            )
            st.table(z_df)
