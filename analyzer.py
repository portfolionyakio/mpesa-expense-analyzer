import csv
import re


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


def parse_messages(file_path):
  pattern = re.compile(
      r"^(?P<tx_id>[A-Z0-9]+)\s+Confirmed\.\s+Ksh(?P<amount>[\d,]+\.\d{2})\s+"
      r"(?:sent to|paid to)\s+(?P<recipient>.+?)\s+on\s+(?P<date>\d{2}/\d{2}/\d{2})\s+"
      r"at\s+(?P<time>\d{1,2}:\d{2}\s+[AP]M).*?Transaction cost,\s+Ksh(?P<cost>[\d,]+\.\d{2})\."
  )

  transactions = []
  with open(file_path, "r", encoding="utf-8") as file:
    for line in file:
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
            "Transaction_ID": data["tx_id"],
            "Date": data["date"],
            "Time": data["time"],
            "Recipient": data["recipient"].strip("."),
            "Category": category,
            "Amount_KES": amount,
            "Cost_KES": cost,
        })
  return transactions


def export_to_csv(transactions, output_file="cleaned_expenses.csv"):
  if not transactions:
    return
  keys = transactions[0].keys()
  with open(output_file, "w", newline="", encoding="utf-8") as output:
    writer = csv.DictWriter(output, fieldnames=keys)
    writer.writeheader()
    writer.writerows(transactions)


def print_summary(transactions):
  total_spent = sum(t["Amount_KES"] for t in transactions)
  total_fees = sum(t["Cost_KES"] for t in transactions)

  category_totals = {}
  for t in transactions:
    cat = t["Category"]
    category_totals[cat] = category_totals.get(cat, 0) + t["Amount_KES"]

  print("=== M-PESA EXPENSE SUMMARY ===")
  print(f"Total Transactions Parsed: {len(transactions)}")
  print(f"Total Spent: KES {total_spent:,.2f}")
  print(f"Total Transaction Fees: KES {total_fees:,.2f}\n")
  print("--- Spending by Category ---")
  for cat, amount in category_totals.items():
    print(f"{cat}: KES {amount:,.2f}")


if __name__ == "__main__":
  parsed_data = parse_messages("sample_messages.txt")
  print_summary(parsed_data)
  export_to_csv(parsed_data)
  print("\nSaved structured data to 'cleaned_expenses.csv'.")
