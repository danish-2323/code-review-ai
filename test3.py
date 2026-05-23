# test.py

password = "admin123"

api_key = "sk-test-123456789"

user_input = input("Enter command: ")

eval(user_input)

query = "SELECT * FROM users WHERE username = '" + user_input + "'"

print(query)