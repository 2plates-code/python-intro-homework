import csv
import math
import sys
from collections import defaultdict

FILE_PATH = "../python-intro-homework/week-8/data/messy_data.csv"

clean_rows = []   # successfully parsed rows (list of dicts)
skipped = []      # (line number, reason) for rows that failed

# 1. Open the file defensively
try:
    csv_file = open(FILE_PATH, newline="", encoding="utf-8")
except FileNotFoundError:
    print(f"Error: could not find '{FILE_PATH}'. Check the path and try again.")
    sys.exit(1)

# 2. Read with DictReader
with csv_file:
    reader = csv.DictReader(csv_file)
    total_rows = 0

    for row in reader:
        total_rows += 1
        line_number = reader.line_num

        # 3. Process each row defensively
        try:
            # Extra columns: DictReader stores the overflow under the key None
            if None in row:
                raise ValueError("extra columns")

            # Missing values show up as None (short row) or "" (blank field)
            name = (row["name"] or "").strip()
            category = (row["category"] or "").strip()
            amount_text = (row["amount"] or "").strip()

            if not name:
                raise ValueError("missing name")
            if not category:
                raise ValueError("missing category")
            if not amount_text:
                raise ValueError("missing amount")

            amount = float(amount_text)  # raises ValueError if not numeric
            if not math.isfinite(amount):
                raise ValueError(f"invalid amount '{amount_text}'")

        except KeyError as e:
            skipped.append((line_number, f"missing column {e}"))
        except ValueError as e:
            skipped.append((line_number, str(e)))
        else:
            # 4. Keep the good row
            clean_rows.append({"name": name, "category": category, "amount": amount})

# 5. Summary
print("=== Summary ===")
print(f"Rows read:     {total_rows}")
print(f"Valid rows:    {len(clean_rows)}")
print(f"Skipped rows:  {len(skipped)}")

if skipped:
    print("\nSkipped details:")
    for line_number, reason in skipped:
        print(f"  line {line_number}: {reason}")

if clean_rows:
    # NEW: print each clean row
    print("\nClean data:")
    for row in clean_rows:
        print(f"{row['name']} | {row['category']} | ${row['amount']:.2f}")

    totals = defaultdict(float)
    for row in clean_rows:
        totals[row["category"]] += row["amount"]

    print(f"\nTotal amount:  {sum(r['amount'] for r in clean_rows):.2f}")
    print("\nTotal by category:")
    for category, total in sorted(totals.items()):
        print(f"  {category}: {total:.2f}")
else:
    print("\nNo valid rows found.")