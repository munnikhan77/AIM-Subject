# Daily Budget Tracker
# Tracks money spent over 3 days and checks it against a $20 daily budget.

# Task 1: Set up variables
name = input("Enter your name: ")
total_spent = 0

print("Hello, " + name + "! Let's track your spending for 3 days.")

# Task 2: Loop once for each of the 3 days
for day in range(1, 4):
    print("\nDay " + str(day))

    # Keep asking until the user types a valid, non-negative number
    valid = False
    while not valid:
        try:
            spent = float(input("Enter money spent today ($): "))
            if spent < 0:
                print("Amount cannot be negative. Please try again.")
            else:
                valid = True
        except ValueError:
            print("Please type numbers only, without the $ sign (e.g. 15.50).")

    total_spent = total_spent + spent

    if spent > 20:
        print("Over your $20 budget today!")
    else:
        print("Great! Under budget today.")

# Task 3: Final summary
print("\nTotal money spent over 3 days: $" + format(total_spent, ".2f"))

if total_spent <= 60:
    print("Overall Result: You stayed under your $60 total budget!")
else:
    print("Overall Result: You went over your $60 total budget!")
