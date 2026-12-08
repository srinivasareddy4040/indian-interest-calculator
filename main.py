"""Interest calculator: simple / compound interest on a monthly or yearly basis."""
import calendar
import sys
from datetime import datetime

DATE_FORMAT = "%d-%m-%Y"
DAYS_IN_MONTH_BASIS = 30.0  # leftover days are charged as days / 30 of a month


# ---------------------------------------------------------------- date helpers
def add_months(dt, n):
    """Add n months to a date; if the day doesn't exist (e.g. 31st), use the last day."""
    m = dt.month - 1 + n
    year = dt.year + m // 12
    month = m % 12 + 1
    day = min(dt.day, calendar.monthrange(year, month)[1])
    return dt.replace(year=year, month=month, day=day)


def calculate_months_and_days(start, end):
    """Return (full_months, remaining_days) between two dates (never negative)."""
    months = (end.year - start.year) * 12 + (end.month - start.month)
    if add_months(start, months) > end:
        months -= 1
    anchor = add_months(start, months)
    return months, (end - anchor).days


# ------------------------------------------------------------ interest engine
def period_months_for(basis):
    """Convert the basis letter to months per period: "M" -> 1, "Y" -> 12."""
    if isinstance(basis, str):
        letter = basis.strip().upper()
        if letter in ("M", "MONTHLY"):
            return 1
        if letter in ("Y", "YEARLY"):
            return 12
    raise ValueError('basis must be "M" (monthly) or "Y" (yearly)')


def calculate_schedule(principal, rate_per_period, start_date, total_months,
                       remaining_days, interest_type, basis):
    """
    Build the schedule on a Monthly (basis="M") or Yearly (basis="Y") basis.

    rate_per_period : % for one period (monthly rate for "M", yearly rate for "Y")
    total_months    : how many full months are between start and end
    Simple   : every period earns principal * rate; principal never grows.
    Compound : every period earns (opening balance) * rate and is added to the balance.
    Whatever is left after the full periods (extra months + days) is charged as a
    fraction of one period.
    """
    period_months = period_months_for(basis)
    full_periods = total_months // period_months
    extra_months = total_months % period_months

    rows = []
    balance = principal
    periods_interest = 0.0

    for i in range(1, full_periods + 1):
        period_start = add_months(start_date, (i - 1) * period_months)
        period_end = add_months(start_date, i * period_months)

        base = principal if interest_type == "S" else balance
        interest = base * rate_per_period / 100

        opening = balance
        balance += interest
        periods_interest += interest

        rows.append({"no": i, "from": period_start, "to": period_end,
                     "opening": opening, "interest": interest, "closing": balance})

    # Leftover part (extra months + days) as a fraction of one period
    fraction = (extra_months + remaining_days / DAYS_IN_MONTH_BASIS) / period_months
    if interest_type == "S":
        leftover_interest = principal * rate_per_period / 100 * fraction
    else:
        leftover_interest = balance * ((1 + rate_per_period / 100) ** fraction - 1)

    total_interest = periods_interest + leftover_interest

    return {
        "rows": rows,
        "full_periods": full_periods,
        "extra_months": extra_months,
        "periods_interest": periods_interest,
        "leftover_interest": leftover_interest,
        "total_interest": total_interest,
        "final_amount": principal + total_interest,
        "balance_after_periods": balance,
    }


def interest_up_to(principal, rate_per_period, start_date, upto_date,
                   interest_type, basis):
    """Total interest from start_date up to upto_date."""
    m, d = calculate_months_and_days(start_date, upto_date)
    return calculate_schedule(principal, rate_per_period, start_date, m, d,
                              interest_type, basis)["total_interest"]


# ---------------------------------------------------------------- input helpers
def ask_float(prompt, allow_zero=False):
    while True:
        try:
            value = float(input(prompt).replace(",", "").strip())
            if value < 0 or (value == 0 and not allow_zero):
                print("Please enter a positive number.")
                continue
            return value
        except ValueError:
            print("Invalid number. Please try again.")


def ask_choice(prompt, choices):
    while True:
        value = input(prompt).strip().upper()
        if value in choices:
            return value
        print(f"Please enter one of: {', '.join(choices)}")


def ask_dates():
    while True:
        try:
            start = datetime.strptime(input("Enter Start Date (DD-MM-YYYY): ").strip(), DATE_FORMAT)
            end = datetime.strptime(input("Enter End Date   (DD-MM-YYYY): ").strip(), DATE_FORMAT)
            if end < start:
                print("Error: End date cannot be before start date. Try again.\n")
                continue
            return start, end
        except ValueError:
            print("Invalid date format! Please use DD-MM-YYYY (e.g., 15-08-2025).\n")


def ask_whole_number(prompt, low, high):
    while True:
        try:
            value = int(input(prompt).strip())
            if low <= value <= high:
                return value
            print(f"Please enter a whole number between {low} and {high}.")
        except ValueError:
            print("Invalid number. Please enter a whole number (e.g., 18).")


def ask_start_and_months():
    """Ask for a start date and a number of months; the end date is worked out."""
    while True:
        try:
            start = datetime.strptime(input("Enter Start Date (DD-MM-YYYY): ").strip(), DATE_FORMAT)
            break
        except ValueError:
            print("Invalid date format! Please use DD-MM-YYYY (e.g., 15-08-2025).\n")
    months = ask_whole_number("How many months? ", 1, 1200)
    return start, add_months(start, months)


# ------------------------------------------------------------------------ main
def run_interactive():
    """Ask the questions, print the report and return the final total amount."""
    print("=== Interest Calculator ===\n")

    mode = ask_choice("Enter the duration as Dates or Months? (D/M): ", ["D", "M"])
    if mode == "D":
        start_date, end_date = ask_dates()
    else:
        start_date, end_date = ask_start_and_months()
    total_months, remaining_days = calculate_months_and_days(start_date, end_date)
    total_exact_days = (end_date - start_date).days
    print(f"\nDuration: {total_months} months and {remaining_days} days "
          f"(Total: {total_exact_days} days)")

    principal = ask_float("\nEnter Principal Amount (₹): ")
    interest_type = ask_choice("Select Interest Type - Simple or Compound? (S/C): ", ["S", "C"])

    # Calculation basis: yearly or monthly
    basis = ask_choice("Calculate interest on a Yearly or Monthly basis? (Y/M): ", ["Y", "M"])

    rate_type = ask_choice("Is the interest rate Yearly or Monthly? (Y/M): ", ["Y", "M"])
    rate = ask_float("Enter Interest Rate (%): ", allow_zero=True)

    if rate_type == "Y":
        yearly_rate, monthly_rate = rate, rate / 12
    else:
        monthly_rate, yearly_rate = rate, rate * 12

    if basis == "Y":
        rate_per_period = yearly_rate
        period_name, basis_label = "Year", "Yearly"
    else:
        rate_per_period = monthly_rate
        period_name, basis_label = "Month", "Monthly"

    result = calculate_schedule(principal, rate_per_period, start_date, total_months,
                                remaining_days, interest_type, basis)

    type_label = "Simple Interest" if interest_type == "S" else "Compound Interest"
    base_monthly_interest = principal * monthly_rate / 100
    base_daily_interest = base_monthly_interest / DAYS_IN_MONTH_BASIS

    n = result["full_periods"]
    extra_months = result["extra_months"]
    if basis == "Y":
        leftover_label = f"{extra_months} Month(s) {remaining_days} Day(s)"
    else:
        leftover_label = f"{remaining_days} Day(s)"

    # ---- Header
    line = "=" * 78
    print("\n" + line)
    print("INTEREST CALCULATION".center(78))
    print(line)
    print(f"Interest Type    : {type_label} ({basis_label} basis)")
    print(f"Period           : {start_date:%d-%m-%Y}  to  {end_date:%d-%m-%Y}")
    print(f"Duration         : {total_months} Months, {remaining_days} Days ({total_exact_days} days)")
    print(f"Principal        : ₹{principal:,.2f}")
    print(f"Rate             : {monthly_rate:.4f}% per month  |  {yearly_rate:.2f}% per year")
    print(f"Interest / Month : ₹{base_monthly_interest:,.2f}   (on principal)")
    print(f"Interest / Day   : ₹{base_daily_interest:,.2f}   (on principal)")

    # ---- STEP 1: Period by period
    print("\n" + line)
    print(f"STEP 1: {period_name.upper()}-BY-{period_name.upper()} BREAKDOWN".center(78))
    print(line)
    if result["rows"]:
        print(f"{period_name:<6}{'Period':<25}{'Opening (₹)':>15}{'Interest (₹)':>15}{'Closing (₹)':>16}")
        print("-" * 78)
        for r in result["rows"]:
            period = f"{r['from']:%d-%m-%y} to {r['to']:%d-%m-%y}"
            print(f"{r['no']:<6}{period:<25}{r['opening']:>15,.2f}"
                  f"{r['interest']:>15,.2f}{r['closing']:>16,.2f}")
        print("-" * 78)
    else:
        print(f"No full {period_name.lower()}s in this duration.")
    print(f"TOTAL INTEREST FOR {n} {period_name.upper()}(S)".ljust(46)
          + f"₹{result['periods_interest']:>15,.2f}")
    print(f"Amount after {n} {period_name.lower()}(s)".ljust(46)
          + f"₹{result['balance_after_periods']:>15,.2f}")

    # ---- STEP 2: Remaining part
    print("\n" + line)
    print("STEP 2: REMAINING PERIOD".center(78))
    print(line)
    if extra_months > 0 or remaining_days > 0:
        if interest_type == "S":
            print(f"Simple interest on principal for {leftover_label}")
        else:
            print(f"Interest on ₹{result['balance_after_periods']:,.2f} for {leftover_label}")
    print(f"INTEREST FOR {leftover_label.upper()}".ljust(46)
          + f"₹{result['leftover_interest']:>15,.2f}")

    # ---- STEP 3: Combined result
    print("\n" + line)
    print("STEP 3: FINAL RESULT".center(78))
    print(line)
    print("Principal Amount".ljust(46) + f"₹{principal:>15,.2f}")
    print(f"Interest for {n} {period_name}(s)".ljust(46) + f"₹{result['periods_interest']:>15,.2f}")
    print(f"Interest for {leftover_label}".ljust(46) + f"₹{result['leftover_interest']:>15,.2f}")
    print("-" * 78)
    print("TOTAL INTEREST".ljust(46) + f"₹{result['total_interest']:>15,.2f}")
    print("FINAL TOTAL AMOUNT (Principal + Interest)".ljust(46) + f"₹{result['final_amount']:>15,.2f}")
    print(line)

    # ---- Today's accumulated interest
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    if today < start_date:
        print("\nToday's accumulated interest: ₹0.00 (start date is in the future)")
    else:
        calc_date = min(today, end_date)
        todays_interest = interest_up_to(principal, rate_per_period, start_date,
                                         calc_date, interest_type, basis)
        print(f"\nAccumulated interest as of {calc_date:%d-%m-%Y}: ₹{todays_interest:,.2f}")

    # ---- Return the total amount to the user
    print("\n" + "*" * 78)
    print(f"TOTAL AMOUNT TO BE PAID : ₹{result['final_amount']:,.2f}".center(78))
    print(f"(Principal ₹{principal:,.2f} + Interest ₹{result['total_interest']:,.2f})".center(78))
    print("*" * 78)

    return result["final_amount"]


def main():
    """Console-script entry point. Returns a process exit code (0 = success)."""
    try:  # make the rupee sign work on Windows consoles / pipes
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    try:
        run_interactive()
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())