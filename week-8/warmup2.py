#warmup2

while True:
    numerator = input("Enter a number for the numerator: ")
    denominator = input("Enter a number for the denominator: ")
    try:
        quotient = float(numerator) / float(denominator)
    except ValueError:
        print("That's not a valid number. Please try again.")
    except ZeroDivisionError:
        print("Can't divide by zero — please try a non-zero denominator.")
    else:
        print(f"{numerator} / {denominator} = {quotient}")
        break