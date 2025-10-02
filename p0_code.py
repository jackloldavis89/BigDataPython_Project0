import csv
import io
from cryptography.fernet import Fernet
from getpass import getpass

users = []
try:
    with open('bank.key', 'rb') as keyFile:
        key = keyFile.read()
        fernet = Fernet(key)
    print("Key file found!")
except:
    print("No key file! Exiting...")
    exit()

#load all users into a list
def load_user_data(filename):
    #decrypt
    print("Decrypting...")
    with open(filename, 'rb') as csvfile:
        encrypted = csvfile.read()
    decrypted = fernet.decrypt(encrypted)
    csvfile = io.StringIO(decrypted.decode('utf-8'))
    #load
    print("Loading...")
    data = csv.DictReader(csvfile)
    for row in data:
        users.append(row)

#save all users to a csv
def save_user_data(filename):
    #save
    print("Saving...")
    csvfile = io.StringIO()
    writer = csv.writer(csvfile)
    writer.writerow(["username", "password", "balance"])
    for user in users:
        writer.writerow([user["username"], user["password"], user['balance']])
    #encrypt
    print("Encrypting...")
    csv_b = csvfile.getvalue().encode("utf-8")
    encrypted = fernet.encrypt(csv_b)
    with open(filename, 'wb') as csvfile:
        csvfile.write(encrypted)

#attempt to find user using username and password
def login(username, password):
    user_id = -1
    for i in range(len(users)):
        if username == users[i]['username'] and password == users[i]['password']:
            user_id = i
    return user_id

#create new user
def register(filename):
    print("Register a new account...")
    username = input("Username: ")
    password = ""
    confirm_password = "*"
    while password != confirm_password:
        password = getpass()
        confirm_password = getpass()
        if password != confirm_password:
            print("Passwords do not match!")
    #if user does not already exist
    if login(username, password) == -1:
        users.append({'username':username,'password':password,'balance':0})
        print("Registration success!")
        save_user_data(filename)
        return len(users) - 1
    else:
        print("Registration failure!")
        return -1

#deposit into account
def deposit(amount):
    if(currentUser == -1):
        return
    try:
        newBalance = float(users[currentUser]['balance']) + float(amount)
        users[currentUser]['balance'] = newBalance
    except:
        print("Amount entered is invalid!")

#withdraw from account
def withdraw(amount):
    if(currentUser == -1):
        return
    try:
        newBalance = float(users[currentUser]['balance']) - float(amount)
        users[currentUser]['balance'] = newBalance
    except:
        print("Amount entered is invalid!")

if __name__ == "__main__":
    #set database file and load from it
    db_file = 'users.csv'
    load_user_data(db_file)
    #print(users)
    #set current user and prompt for registration or login, keep prompting until valid user is found
    currentUser = -1
    while(currentUser == -1):
            register_or_login = input("Login by typing 'l', register by typing 'r': ")
            if(register_or_login.lower() == 'r'):
                currentUser = register(db_file)
            elif(register_or_login.lower() == 'l'):
                username = input("Username: ")
                password = getpass()
                currentUser = login(username, password)
                if currentUser == -1:
                    print("Login failure!")
                else:
                    print(f"Login successful! Welcome back {users[currentUser]['username']}")
    #set current prompt for banking, keep prompting until exit, on exit save to database file
    currentPrompt = ''
    while(currentPrompt.lower() != 'e'):
        currentPrompt = input(f"Deposit(d) or Withdrawl(w) out of current balance ${users[currentUser]['balance']}, or Exit and save(e): ")
        if(currentPrompt.lower() == 'd'):
            deposit(input("How much to deposit: "))
        if(currentPrompt.lower() == 'w'):
            withdraw(input("How much to withdraw: "))
    save_user_data(db_file)