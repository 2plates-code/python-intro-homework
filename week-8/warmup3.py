#warmup3

try:
    with open('../data/missing.txt', 'r') as file:
        content = file.read()
        print(content)
except FileNotFoundError as e:
    print(f"An error occurred: {e}. '../data/missing.txt' was not found. Please check the file path and try again")
else:
    print("File read successfully.")