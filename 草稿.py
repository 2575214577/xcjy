import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns


df = pd.read_csv('app/database/Account_password.csv')
print(df)
new_user = {
    'username': 'qwe',
    'password': 'q12345'
}

df = pd.concat([df, pd.DataFrame([new_user])], ignore_index=True)
print(df)
print(type(df['username'][0]), type(df['password'][0]))
print(type(df['username'][1]), type(df['password'][1]))

username = input('username: ')
password = input('password: ')

user_data = df[df['username'] == username]
# print(user_data)

if not user_data.empty:
    if user_data.iloc[0]['password'] == password:
        print('login success')
    else:
        if user_data.iloc[0]['password'] == int(password):
            print('login success')
        else:
            print('password error')
else:
    print('password error')







