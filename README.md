# interest-calculator

Simple and compound interest calculator. It asks a few questions in the terminal
and prints a full report: a month-by-month (or year-by-year) table, the interest
for the remaining days, and the final total amount.

## Install

```bash
pip install interest-calculator
```

## Run

```bash
interest-calculator
# or
python -m interest_calculator
```

## Input

Type your answer and press Enter after each question.

| # | Question | What to type | Example |
|---|----------|--------------|---------|
| 1 | Enter the duration as | `D` for dates or `M` for months | `D` |
| 2 | Start date | `DD-MM-YYYY` | `01-01-2025` |
| 3 | End date (if you chose `D`) | `DD-MM-YYYY`, not before the start date | `16-03-2025` |
| 3 | How many months? (if you chose `M`) | a whole number from 1 to 1200 | `18` |
| 4 | Principal amount | a positive number, commas allowed | `100000` |
| 5 | Interest type | `S` simple or `C` compound | `S` |
| 6 | Calculation basis | `M` monthly or `Y` yearly | `M` |
| 7 | Rate type | `Y` if your rate is per year, `M` if per month | `Y` |
| 8 | Interest rate (%) | a number, 0 or more | `12` |

If you choose `M` in question 1, the end date is worked out for you: the start
date plus the number of months.

Letters can be upper or lower case. Wrong input never crashes the program: it
explains the problem and asks the same question again. Press `Ctrl+C` to cancel.

## Example session

```
=== Interest Calculator ===

Enter the duration as Dates or Months? (D/M): D
Enter Start Date (DD-MM-YYYY): 01-01-2025
Enter End Date   (DD-MM-YYYY): 16-03-2025

Duration: 2 months and 15 days (Total: 74 days)

Enter Principal Amount (₹): 100000
Select Interest Type - Simple or Compound? (S/C): S
Calculate interest on a Yearly or Monthly basis? (Y/M): M
Is the interest rate Yearly or Monthly? (Y/M): Y
Enter Interest Rate (%): 12
```

## Output

The report has a summary, then three steps:

```
Interest Type    : Simple Interest (Monthly basis)
Duration         : 2 Months, 15 Days (74 days)
Principal        : ₹100,000.00
Rate             : 1.0000% per month  |  12.00% per year

STEP 1: MONTH-BY-MONTH BREAKDOWN
Month Period                       Opening (₹)   Interest (₹)     Closing (₹)
1     01-01-25 to 01-02-25          100,000.00       1,000.00      101,000.00
2     01-02-25 to 01-03-25          101,000.00       1,000.00      102,000.00
TOTAL INTEREST FOR 2 MONTH(S)                 ₹       2,000.00

STEP 2: REMAINING PERIOD
INTEREST FOR 15 DAY(S)                        ₹         500.00

STEP 3: FINAL RESULT
Principal Amount                              ₹     100,000.00
Interest for 2 Month(s)                       ₹       2,000.00
Interest for 15 Day(s)                        ₹         500.00
TOTAL INTEREST                                ₹       2,500.00
FINAL TOTAL AMOUNT (Principal + Interest)     ₹     102,500.00

******************************************************************************
                    TOTAL AMOUNT TO BE PAID : ₹102,500.00
                 (Principal ₹100,000.00 + Interest ₹2,500.00)
******************************************************************************
```

It also prints the interest accumulated up to today. With a yearly basis, the
table has one row per year instead of one per month.

## How the interest is calculated

- **Simple:** every period earns `principal × rate`; the principal never grows.
- **Compound:** every period earns `opening balance × rate`, and the interest is
  added to the balance for the next period.
- **Monthly basis:** one period = one month. **Yearly basis:** one period = one year.
- **Leftover days** are charged as `days / 30` of a month. On a yearly basis,
  leftover months and days are charged as a fraction of a year.
- Month ends are handled safely: 31-01-2025 to 01-03-2025 is 1 month 1 day.

## Use in Python

You can skip the questions and call the functions directly:

```python
from datetime import datetime
from interest_calculator import calculate_months_and_days, calculate_schedule

start, end = datetime(2025, 1, 1), datetime(2025, 3, 16)
months, days = calculate_months_and_days(start, end)          # (2, 15)

result = calculate_schedule(
    principal=100000, rate_per_period=1, start_date=start,
    total_months=months,    # how many full months
    remaining_days=days,    # extra days after those months
    interest_type="S",      # "S" simple, "C" compound
    basis="M",              # "M" monthly basis, "Y" yearly basis
)
print(result["total_interest"], result["final_amount"])        # 2500.0 102500.0
```

For a yearly basis use `basis="Y"` and give `rate_per_period` as the yearly rate.
Any other value for `basis` raises a `ValueError`.

`result` is a dictionary with `rows` (the table), `periods_interest`,
`leftover_interest`, `total_interest` and `final_amount`.

## License

MIT
