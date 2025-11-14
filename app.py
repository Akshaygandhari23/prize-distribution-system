# app.py
import streamlit as st
import sqlite3
import pandas as pd
from datetime import datetime

DB_PATH = "prizes.db"

st.set_page_config(page_title="Prize Distributor", page_icon="🏆", layout="wide")

# ---------- Database Setup ----------
def get_conn():
    return sqlite3.connect(DB_PATH, check_same_thread=False)

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            participant_name TEXT NOT NULL,
            domain TEXT NOT NULL,
            score REAL NOT NULL,
            created_at TEXT NOT NULL
        );
    """)
    conn.commit()
    conn.close()

def insert_entry(name, domain, score):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO entries (participant_name, domain, score, created_at) VALUES (?, ?, ?, ?)",
        (name.strip(), domain.strip(), float(score), datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()

def fetch_all_entries():
    conn = get_conn()
    df = pd.read_sql_query("SELECT * FROM entries ORDER BY created_at DESC", conn)
    conn.close()
    return df

def delete_all_entries():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM entries;")
    conn.commit()
    conn.close()

init_db()

# ---------- UI ----------
st.title("🏆 Prize Distribution System (SQL + Streamlit)")
st.write("Enter participant name, domain and score. Click **Fetch Prizes** to get 1st, 2nd, 3rd winners.")

left, right = st.columns([2,1])

# ---------- Entry Form ----------
with left:
    st.header("Add Entry")
    with st.form("entry_form", clear_on_submit=True):
        name = st.text_input("Participant Name")
        domain = st.text_input("Domain (e.g., Coding, AI, Design)")
        score = st.number_input("Score", min_value=0.0, max_value=1000.0, step=0.5)
        submitted = st.form_submit_button("Save")

        if submitted:
            if name.strip() == "" or domain.strip() == "":
                st.error("Please enter both name and domain.")
            else:
                insert_entry(name, domain, score)
                st.success(f"Saved: {name} | {domain} | {score}")
                st.rerun()

# ---------- Tools ----------
with right:
    st.header("Tools")
    if st.button("Reset All Data"):
        delete_all_entries()
        st.success("All data deleted.")
        st.rerun()

    if st.button("Load Sample Data"):
        sample = [
            ("Akshay Kumar","Coding",92),
            ("Sneha Reddy","Coding",88),
            ("Rahul Verma","Coding",85),
            ("Meera Singh","Design",95),
            ("Priya Sharma","Design",78),
            ("Ananya Rao","AI",93),
            ("Rohan Mehta","AI",90),
            ("Vikram Das","AI",87),
            ("Gowtham Sai","Quiz",80),
            ("Niharika Joshi","Quiz",82),
        ]
        for n, d, s in sample:
            insert_entry(n, d, s)
        st.success("Sample data added.")
        st.rerun()

st.markdown("---")

# ---------- Show entries ----------
st.subheader("All entries")
df_entries = fetch_all_entries()

if df_entries.empty:
    st.info("No data yet.")
else:
    st.dataframe(df_entries)

# ============================================================
#           FETCH PRIZES BUTTON  (1st, 2nd, 3rd prizes)
# ============================================================
st.markdown("---")
st.subheader("🎯 Prize Results (Separate tables per domain)")

def compute_winners(df):
    """Returns 1st, 2nd, 3rd winners per domain as a DataFrame with columns [domain, rank, participant_name, score]."""
    if df.empty:
        return pd.DataFrame(columns=["domain","rank","participant_name","score"])

    df2 = df.copy()
    # normalize domain key for grouping but keep original display via mode
    df2["domain_norm"] = df2["domain"].str.lower().str.strip()

    winners = []
    for d_norm, group in df2.groupby("domain_norm", sort=True):
        group = group.sort_values("score", ascending=False).reset_index(drop=True)
        display_domain = group["domain"].mode()[0] if not group["domain"].mode().empty else d_norm
        for i in range(min(3, len(group))):
            winners.append({
                "domain": display_domain,
                "rank": ["1st", "2nd", "3rd"][i],
                "participant_name": group.loc[i, "participant_name"],
                "score": group.loc[i, "score"]
            })
    return pd.DataFrame(winners)

# ---------- NEW: Fetch Prizes and display separate tables ----------
if st.button("🏆 Fetch Prizes"):
    winners_df = compute_winners(df_entries)

    if winners_df.empty:
        st.warning("Not enough data to compute winners.")
    else:
        st.success("Prize winners computed successfully!")

        # prepare domain list and tables
        domains = winners_df["domain"].unique().tolist()

        # layout: 3 tables per row
        per_row = 3
        for i in range(0, len(domains), per_row):
            cols = st.columns(per_row)
            for j, dom in enumerate(domains[i:i+per_row]):
                col = cols[j]
                col.markdown(f"### 🏅 {dom}")
                dom_table = winners_df[winners_df["domain"] == dom].copy()
                if dom_table.empty:
                    col.info("No winners for this domain.")
                    continue
                dom_table = dom_table[["rank", "participant_name", "score"]].set_index("rank")
                col.table(dom_table)

        # download full winners CSV
        csv_winners = winners_df.to_csv(index=False).encode("utf-8")
        st.download_button("Download Winners CSV", data=csv_winners,
                           file_name="winners.csv", mime="text/csv")

st.markdown("---")
st.write("Made with ❤️ using SQL + Streamlit")
