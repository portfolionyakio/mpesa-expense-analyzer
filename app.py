import re
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="M-Pesa Expense Analyzer", page_icon="💸", layout="centered"
)


def categorize_transaction(recipient):
  recipient_upper = recipient.upper()
  if any(
      word in recipient_upper for word in ["KPLC", "WATER", "ZUKU", "SAFARICOM"]
  ):
    return "Utilities & Bills"
  elif any(
      word in recipient_upper for word in ["NAIVAS", "CARREFOUR", "QUICKMART"]
  ):
    return "Groceries & Shopping"
  elif any(
      word in recipient_upper for word in ["METRO", "UBER", "BOLT", "FUEL"]
  ):
    return "Transport"
  else:
    return "Personal Transfers"


def parse_messages(raw_text):
  pattern = re.compile(
      r"^(?P<tx_id>[A-Z0-9]+)\s+Confirmed\.\s+Ksh(?P<amount>[\d,]+\.\d{2})\s+"
      r"(?:sent to|paid to)\s+(?P<recipient>.+?)\s+on\s+(?P<date>\d{2}/\d{2}/\d{2})\s+"
      r"at\s+(?P<time>\d{1,2}:\d{2}\s+[AP]M).*?Transaction cost,\s+Ksh(?P<cost>[\d,]+\.\d{2})\."
  )

  transactions = []
  for line in raw_text.strip().splitlines():
    line = line.strip()
    if not line:
      continue
    match = pattern.search(line)
    if match:
      data = match.groupdict()
      amount = float(data["amount"].replace(",", ""))
      cost = float(data["cost"].replace(",", ""))
      category = categorize_transaction(data["recipient"])

      transactions.append({
          "Transaction ID": data["tx_id"],
          "Date": data["date"],
          "Time": data["time"],
          "Recipient": data["recipient"].strip("."),
          "Category": category,
          "Amount (KES)": amount,
          "Fee (KES)": cost,
      })
  return pd.DataFrame(transactions)


# --- Website Interface ---
st.title("💸 M-Pesa Expense Analyzer")
st.write(
    "Paste your raw M-Pesa confirmation SMS messages below to extract spending"
    " insights and download a clean CSV."
)

sample_data = (
    "QWE123RTY4 Confirmed. Ksh1,500.00 sent to JOHN DOE 0712345678 on 20/11/26"
    " at 2:15 PM. New M-PESA balance is Ksh4,200.50. Transaction cost,"
    " Ksh23.00.\nASD456FGH7 Confirmed. Ksh850.00 paid to NAIVAS SUPERMARKET. on"
    " 21/11/26 at 5:30 PM. New M-PESA balance is Ksh3,350.50. Transaction cost,"
    " Ksh0.00.\nZXC789VBN0 Confirmed. Ksh2,000.00 paid to KPLC PREPAID. on"
    " 22/11/26 at 9:10 AM. New M-PESA balance is Ksh1,350.50. Transaction cost,"
    " Ksh0.00.\nQAZ147WSX2 Confirmed. Ksh300.00 sent to SUPER METRO SACCO on"
    " 23/11/26 at 8:05 AM. New M-PESA balance is Ksh1,045.50. Transaction cost,"
    " Ksh5.00."
)

raw_input = st.text_area(
    "Paste SMS Messages (one per line):", value=sample_data, height=180
)

if st.button("Analyze Expenses", type="primary"):
  df = parse_messages(raw_input)

  if df.empty:
    st.warning(
        "No valid M-Pesa messages detected. Check that each message is on a"
        " single line."
    )
  else:
    # Summary Metrics
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Spent", f"KES {df['Amount (KES)'].sum():,.2f}")
    col2.metric("Transaction Fees", f"KES {df['Fee (KES)'].sum():,.2f}")
    col3.metric("Transactions", len(df))

    # Category Chart
    st.subheader("Spending by Category")
    category_summary = df.groupby("Category")["Amount (KES)"].sum()
    st.bar_chart(category_summary)

    # Data Table
    st.subheader("Extracted Transactions")
    st.dataframe(df, use_container_width=True)

    # CSV Download Button
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Clean CSV",
        data=csv,
        file_name="mpesa_expenses.csv",
        mime="text/csv",
    )
