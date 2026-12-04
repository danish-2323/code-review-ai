API_KEY = "sk-live-secret-key"

password = "admin123"

user_input = input("Enter command: ")

eval(user_input)

query = "SELECT * FROM users WHERE id = '" + input("ID: ") + "'"