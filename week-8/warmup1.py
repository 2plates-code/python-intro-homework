# warmup1

while True:
    user_input = input("Enter a number: ")
    try:
        number = float(user_input)
    except ValueError:
        print("That's not a valid number. Please try again.")
    else:
        print(f"You entered: {number}")
        break