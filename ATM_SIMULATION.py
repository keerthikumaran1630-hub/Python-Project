"""
============================================================
   VaultX - Smart ATM Console System
   Project: ATM Simulation
   Concepts: Input, Operators, Conditional, Loop,
             Functions, Exception Handling
============================================================

INSTRUCTIONS:
1. Run the program using: python vaultx_atm.py
2. Choose your language greeting at startup (Tamil/Hindi/English).
3. Enter your Card Number from the available accounts below.
4. Enter your 4-digit PIN. You have only 3 attempts before account locks.
5. After login, use the menu (1-8) to perform ATM operations.
6. PIN is masked as **** while typing for security.
7. Withdrawal limit is Rs.10,000 per day — system tracks it automatically.
8. Every 5th withdrawal earns Rs.50 cashback reward automatically.
9. Mini Statement shows your last 5 transactions with type and amount.
10. On Exit, a full Session Log summary is printed before logout.

TEST ACCOUNTS:
  Card: 1001  PIN: 1234  (Savings)
  Card: 1002  PIN: 5678  (Current)
  Card: 1003  PIN: 9999  (Savings)
============================================================
"""

import datetime
import sys

# ─────────────────────────────────────────────
#  ACCOUNT DATABASE (hardcoded for simulation)
# ─────────────────────────────────────────────
accounts = {
    "1001": {
        "pin": "1234",
        "name": "Pooja Priya",
        "balance": 25000.00,
        "account_type": "Savings",
        "locked": False,
        "daily_withdrawn": 0.0,
        "withdrawal_count": 0,
        "transactions": []
    },
    "1002": {
        "pin": "5678",
        "name": "Ravi Kumar",
        "balance": 80000.00,
        "account_type": "Current",
        "locked": False,
        "daily_withdrawn": 0.0,
        "withdrawal_count": 0,
        "transactions": []
    },
    "1003": {
        "pin": "9999",
        "name": "Anitha Devi",
        "balance": 12000.00,
        "account_type": "Savings",
        "locked": False,
        "daily_withdrawn": 0.0,
        "withdrawal_count": 0,
        "transactions": []
    }
}

DAILY_LIMIT_SAVINGS  = 10000.0
DAILY_LIMIT_CURRENT  = 25000.0
CASHBACK_EVERY       = 5
CASHBACK_AMOUNT      = 50.0

session_log = []  # tracks all actions in this session

# ─────────────────────────────────────────────
#  HELPER UTILITIES
# ─────────────────────────────────────────────
def divider(char="=", length=50):
    print(char * length)

def timestamp():
    return datetime.datetime.now().strftime("%d-%m-%Y %H:%M:%S")

def log_session(msg):
    session_log.append(f"[{timestamp()}] {msg}")

def add_transaction(card, txn_type, amount):
    entry = f"{txn_type:<12} Rs.{amount:>10.2f}  on {timestamp()}"
    accounts[card]["transactions"].append(entry)
    if len(accounts[card]["transactions"]) > 20:
        accounts[card]["transactions"].pop(0)

# ─────────────────────────────────────────────
#  FUNCTION 1: MULTI-LANGUAGE GREETING
# ─────────────────────────────────────────────
def show_greeting():
    import random
    greetings = [
        "வணக்கம்! VaultX ATM-க்கு வரவேற்கிறோம்!",   # Tamil
        "नमस्ते! VaultX ATM में आपका स्वागत है!",       # Hindi
        "Welcome to VaultX Smart ATM System!"            # English
    ]
    divider()
    print("       🏧  V A U L T X  ATM  🏧")
    divider()
    print(f"  {random.choice(greetings)}")
    divider()
    print(f"  Date & Time : {timestamp()}")
    divider()

# ─────────────────────────────────────────────
#  FUNCTION 2: PIN MASKING INPUT
# ─────────────────────────────────────────────
def get_masked_pin(prompt="  Enter PIN: "):
    """Masks PIN input as **** on screen"""
    print(prompt, end="", flush=True)
    pin = ""
    try:
        # Try Windows masking first
        while True:
            ch = msvcrt.getwch()
            if ch in ('\r', '\n'):
                break
            elif ch == '\x08':  # backspace
                if pin:
                    pin = pin[:-1]
                    print('\b \b', end="", flush=True)
            else:
                pin += ch
                print("*", end="", flush=True)
        print()
    except Exception:
        # Fallback for non-Windows (Linux/Mac/Colab)
        pin = input()
    return pin

# ─────────────────────────────────────────────
#  FUNCTION 3: CARD + PIN VALIDATION
# ─────────────────────────────────────────────
def login():
    """Handles card entry and PIN validation with 3-attempt lock"""
    divider("-")
    print("  🔐  CARD AUTHENTICATION")
    divider("-")

    try:
        card = input("  Enter Card Number : ").strip()
    except KeyboardInterrupt:
        print("\n  Session cancelled.")
        sys.exit()

    # Check if card exists
    if card not in accounts:
        print("\n  ❌  Invalid Card Number. Please try again.")
        log_session("Failed login - invalid card number entered")
        return None

    acc = accounts[card]

    # Check if account is already locked
    if acc["locked"]:
        divider()
        print("  🚨  FRAUD ALERT: Your account is LOCKED!")
        print("  Please visit the nearest branch with your ID proof.")
        divider()
        log_session(f"Blocked login attempt on locked account {card}")
        return None

    # PIN validation loop — 3 attempts
    max_attempts = 3
    for attempt in range(1, max_attempts + 1):
        pin = get_masked_pin(f"  Enter PIN (Attempt {attempt}/{max_attempts}): ")

        if pin == acc["pin"]:
            print(f"\n  ✅  Welcome, {acc['name']}!")
            print(f"  Account Type : {acc['account_type']}")
            log_session(f"Successful login - Card {card} ({acc['name']})")
            return card
        else:
            remaining = max_attempts - attempt
            if remaining > 0:
                print(f"  ⚠️   Wrong PIN! {remaining} attempt(s) remaining.\n")
            else:
                # Lock the account after 3 wrong PINs
                acc["locked"] = True
                divider()
                print("  🚨  FRAUD ALERT TRIGGERED!")
                print("  3 wrong PIN attempts detected.")
                print("  Your account has been FROZEN for security.")
                print("  Please visit your branch immediately.")
                divider()
                log_session(f"FRAUD ALERT - Account {card} locked after 3 wrong PINs")

    return None

# ─────────────────────────────────────────────
#  FUNCTION 4: CHECK BALANCE
# ─────────────────────────────────────────────
def check_balance(card):
    acc = accounts[card]
    divider("-")
    print("  💰  BALANCE ENQUIRY")
    divider("-")
    print(f"  Account Holder : {acc['name']}")
    print(f"  Account Type   : {acc['account_type']}")
    print(f"  Available Bal  : Rs. {acc['balance']:,.2f}")
    divider("-")
    log_session("Balance enquiry performed")

# ─────────────────────────────────────────────
#  FUNCTION 5: CASH DEPOSIT
# ─────────────────────────────────────────────
def deposit(card):
    acc = accounts[card]
    divider("-")
    print("  💵  CASH DEPOSIT")
    divider("-")

    try:
        amount = float(input("  Enter Deposit Amount : Rs. "))

        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        if amount > 200000:
            raise ValueError("Single deposit cannot exceed Rs.2,00,000.")

        # Arithmetic operator for deposit
        acc["balance"] = acc["balance"] + amount
        add_transaction(card, "DEPOSIT", amount)
        log_session(f"Deposit of Rs.{amount:.2f}")

        divider("-")
        print(f"  ✅  Rs.{amount:,.2f} deposited successfully!")
        print(f"  Updated Balance : Rs.{acc['balance']:,.2f}")
        divider("-")
        print_receipt("DEPOSIT", acc["name"], amount, acc["balance"])

    except ValueError as e:
        print(f"\n  ❌  Invalid Input: {e}")
        log_session(f"Deposit failed - ValueError: {e}")
    except Exception as e:
        print(f"\n  ❌  Unexpected error: {e}")
        log_session(f"Deposit failed - Error: {e}")

# ─────────────────────────────────────────────
#  FUNCTION 6: CASH WITHDRAWAL WITH DENOMINATION
# ─────────────────────────────────────────────
def withdraw(card):
    acc = accounts[card]
    daily_limit = DAILY_LIMIT_CURRENT if acc["account_type"] == "Current" else DAILY_LIMIT_SAVINGS

    divider("-")
    print("  💸  CASH WITHDRAWAL")
    divider("-")
    print(f"  Daily Limit Used : Rs.{acc['daily_withdrawn']:,.2f} / Rs.{daily_limit:,.2f}")

    try:
        amount = float(input("  Enter Withdrawal Amount : Rs. "))

        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        if amount % 100 != 0:
            raise ValueError("Amount must be in multiples of 100.")
        if amount > acc["balance"]:
            raise ValueError(f"Insufficient balance! Available: Rs.{acc['balance']:,.2f}")

        # Daily limit check using operators + conditional
        if (acc["daily_withdrawn"] + amount) > daily_limit:
            remaining_limit = daily_limit - acc["daily_withdrawn"]
            raise ValueError(
                f"Daily limit exceeded! You can only withdraw Rs.{remaining_limit:,.2f} more today."
            )

        # Perform withdrawal
        acc["balance"]        -= amount
        acc["daily_withdrawn"] += amount
        acc["withdrawal_count"] += 1
        add_transaction(card, "WITHDRAWAL", amount)
        log_session(f"Withdrawal of Rs.{amount:.2f}")

        divider("-")
        print(f"  ✅  Rs.{amount:,.2f} dispensed successfully!")
        print(f"  Remaining Balance : Rs.{acc['balance']:,.2f}")

        # Denomination breakdown
        show_denomination(amount)

        # Cashback reward — every 5th withdrawal
        if acc["withdrawal_count"] % CASHBACK_EVERY == 0:
            acc["balance"] += CASHBACK_AMOUNT
            add_transaction(card, "CASHBACK", CASHBACK_AMOUNT)
            log_session(f"Cashback of Rs.{CASHBACK_AMOUNT:.2f} awarded")
            divider("-")
            print(f"  🎉  CASHBACK REWARD! Rs.{CASHBACK_AMOUNT:.2f} credited to your account!")
            print(f"  (Every {CASHBACK_EVERY}th withdrawal earns cashback)")

        divider("-")
        print_receipt("WITHDRAWAL", acc["name"], amount, acc["balance"])

    except ValueError as e:
        print(f"\n  ❌  Error: {e}")
        log_session(f"Withdrawal failed - {e}")
    except Exception as e:
        print(f"\n  ❌  Unexpected error: {e}")
        log_session(f"Withdrawal failed - Error: {e}")

# ─────────────────────────────────────────────
#  FUNCTION 7: DENOMINATION BREAKDOWN
# ─────────────────────────────────────────────
def show_denomination(amount):
    """Shows how cash will be dispensed in notes"""
    notes   = [2000, 500, 200, 100]
    remain  = int(amount)
    divider("-")
    print("  🧾  DENOMINATION BREAKDOWN:")
    for note in notes:
        count = remain // note
        if count > 0:
            print(f"  Rs.{note:>5} x {count:>3} = Rs.{note * count:>8}")
            remain -= note * count
    divider("-")

# ─────────────────────────────────────────────
#  FUNCTION 8: FUND TRANSFER
# ─────────────────────────────────────────────
def fund_transfer(card):
    acc = accounts[card]
    divider("-")
    print("  🔄  FUND TRANSFER")
    divider("-")

    try:
        receiver_card = input("  Enter Receiver Card Number : ").strip()

        if receiver_card == card:
            raise ValueError("Cannot transfer to your own account.")
        if receiver_card not in accounts:
            raise ValueError("Receiver account not found.")

        receiver = accounts[receiver_card]
        print(f"\n  Receiver Name : {receiver['name']}")
        print(f"  Account Type  : {receiver['account_type']}")

        confirm = input("\n  Confirm transfer? (yes/no) : ").strip().lower()
        if confirm != "yes":
            print("  Transfer cancelled.")
            return

        amount = float(input("  Enter Transfer Amount : Rs. "))

        if amount <= 0:
            raise ValueError("Amount must be greater than zero.")
        if amount > acc["balance"]:
            raise ValueError(f"Insufficient balance! Available: Rs.{acc['balance']:,.2f}")

        # Transfer using arithmetic operators
        acc["balance"]      -= amount
        receiver["balance"] += amount

        add_transaction(card, "TRANSFER OUT", amount)
        add_transaction(receiver_card, "TRANSFER IN", amount)
        log_session(f"Transferred Rs.{amount:.2f} to card {receiver_card} ({receiver['name']})")

        divider("-")
        print(f"  ✅  Rs.{amount:,.2f} transferred to {receiver['name']}!")
        print(f"  Your Balance : Rs.{acc['balance']:,.2f}")
        divider("-")
        print_receipt("TRANSFER", acc["name"], amount, acc["balance"])

    except ValueError as e:
        print(f"\n  ❌  Error: {e}")
        log_session(f"Transfer failed - {e}")
    except Exception as e:
        print(f"\n  ❌  Unexpected error: {e}")
        log_session(f"Transfer failed - Error: {e}")

# ─────────────────────────────────────────────
#  FUNCTION 9: MINI STATEMENT (LAST 5 TXNs)
# ─────────────────────────────────────────────
def mini_statement(card):
    acc = accounts[card]
    divider("-")
    print("  📋  MINI STATEMENT — Last 5 Transactions")
    divider("-")

    txns = acc["transactions"]

    if not txns:
        print("  No transactions found in this session.")
    else:
        last5 = txns[-5:]  # loop concept: slicing last 5
        for i, txn in enumerate(last5, 1):
            print(f"  {i}. {txn}")

    divider("-")
    log_session("Mini statement viewed")

# ─────────────────────────────────────────────
#  FUNCTION 10: CHANGE PIN
# ─────────────────────────────────────────────
def change_pin(card):
    acc = accounts[card]
    divider("-")
    print("  🔑  CHANGE PIN")
    divider("-")

    try:
        old_pin = get_masked_pin("  Enter Current PIN  : ")

        if old_pin != acc["pin"]:
            raise ValueError("Current PIN is incorrect.")

        new_pin = get_masked_pin("  Enter New PIN (4 digits): ")

        if not new_pin.isdigit():
            raise ValueError("PIN must contain only digits.")
        if len(new_pin) != 4:
            raise ValueError("PIN must be exactly 4 digits.")
        if new_pin == old_pin:
            raise ValueError("New PIN cannot be same as old PIN.")

        confirm_pin = get_masked_pin("  Confirm New PIN    : ")

        if new_pin != confirm_pin:
            raise ValueError("PINs do not match. Try again.")

        acc["pin"] = new_pin
        print("\n  ✅  PIN changed successfully!")
        log_session("PIN changed successfully")

    except ValueError as e:
        print(f"\n  ❌  Error: {e}")
        log_session(f"PIN change failed - {e}")
    except Exception as e:
        print(f"\n  ❌  Unexpected error: {e}")

# ─────────────────────────────────────────────
#  FUNCTION 11: RECEIPT GENERATOR
# ─────────────────────────────────────────────
def print_receipt(txn_type, name, amount, balance):
    print("\n  ─── TRANSACTION RECEIPT ───────────────────")
    print(f"  VaultX ATM  |  Ref: VX{datetime.datetime.now().strftime('%H%M%S')}")
    print(f"  Date        : {timestamp()}")
    print(f"  Account     : {name}")
    print(f"  Transaction : {txn_type}")
    print(f"  Amount      : Rs.{amount:,.2f}")
    print(f"  Balance     : Rs.{balance:,.2f}")
    print("  ─────────────────────────────────────────")
    print("  Thank you for using VaultX ATM!")
    print("  ─────────────────────────────────────────\n")

# ─────────────────────────────────────────────
#  FUNCTION 12: SESSION LOG SUMMARY
# ─────────────────────────────────────────────
def print_session_log():
    divider()
    print("  📊  SESSION SUMMARY LOG")
    divider()
    if not session_log:
        print("  No actions recorded.")
    else:
        for i, entry in enumerate(session_log, 1):
            print(f"  {i}. {entry}")
    divider()
#------------------------------------------------------
    # Budget Warning System
#------------------------------------------------------
def budget_warning(self):

        percentage = (self.monthly_spending /
                      self.monthly_budget) * 100

        if percentage >= 100:

            print("🚨 ALERT: Budget Exceeded")

        elif percentage >= 80:
            print("⚠ WARNING: Budget reached 80%")

# ─────────────────────────────────────────────
#  FUNCTION 13: MAIN MENU (LOOP + CONDITIONAL)
# ─────────────────────────────────────────────
def main_menu(card):
    acc = accounts[card]

    while True:  # LOOP — keeps menu running until exit
        divider()
        print(f"  🏧  VaultX ATM  |  {acc['name']}")
        divider()
        print("   1.  Check Balance")
        print("   2.  Cash Deposit")
        print("   3.  Cash Withdrawal")
        print("   4.  Fund Transfer")
        print("   5.  Mini Statement")
        print("   6.  Budget Warning System")
        print("   7.  Change PIN")
        print("   8.  Exit / Logout")
        divider()

        try:
            choice = input("  Enter your choice (1-7): ").strip()

            if choice == "1":
                check_balance(card)
            elif choice == "2":
                deposit(card)
            elif choice == "3":
                withdraw(card)
            elif choice == "4":
                fund_transfer(card)
            elif choice == "5":
                mini_statement(card)
            elif choice =="6":
                budget_warning(card)
            elif choice == "7":
                change_pin(card)
            elif choice == "8":
                divider()
                print(f"  👋  Thank you, {acc['name']}!")
                print("  Please collect your card.")
                print("  Have a great day!")
                log_session("User logged out")
                print_session_log()
                divider()
                break  # exits the while loop
            else:
                print("  ⚠️   Invalid option! Please enter a number between 1-7.")

        except KeyboardInterrupt:
            print("\n\n  Session interrupted. Logging out...")
            log_session("Session interrupted by user")
            print_session_log()
            break
        except Exception as e:
            print(f"  ❌  Unexpected error: {e}")
            log_session(f"Menu error: {e}")

# ─────────────────────────────────────────────
#  MAIN PROGRAM ENTRY POINT
# ─────────────────────────────────────────────
def main():
    show_greeting()

    # Outer loop — allows re-login after failed attempts
    while True:
        card = login()

        if card:
            main_menu(card)
            break
        else:
            try:
                retry = input("\nTry again with another card? (yes/no): ").strip().lower()

                if retry != "yes":
                    print("\nThank you for using VaultX ATM. Goodbye!")
                    break

            except KeyboardInterrupt:
                print("\nGoodbye!")
                break


if __name__ == "__main__":
    main()

