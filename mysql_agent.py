import os
import glob
import mysql.connector
from mysql.connector import Error
from colorama import Fore, Style, init

def connect_to_mysql(host, port, user, password, database):
    try:
        initial_conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database="test" 
        )
        if initial_conn.is_connected():
            print(Fore.LIGHTGREEN_EX + "Test connection is successful!")
        else:
            print(Fore.LIGHTRED_EX + "Test connection is unsuccessful...")

        cursor = initial_conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{database}` CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;")
        print(Fore.LIGHTGREEN_EX + f"Database `{database}` has been successfully created!")
        cursor.close()
        initial_conn.close()

        final_conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database
        )
        if final_conn.is_connected():
            print(Fore.LIGHTGREEN_EX + f"Connected to `{database}`!")
            return final_conn

    except Error as e:
        print(Fore.LIGHTRED_EX + f"Error: {e}")
        return None

def execute_sql_file(connection, sql_file_path):
    try:
        with open(sql_file_path, 'r', encoding='utf-8') as file:
            sql_statements = file.read()

        cursor = connection.cursor()
        for statement in sql_statements.split(';'):
            stmt = statement.strip()
            if stmt:
                cursor.execute(stmt)
        connection.commit()
        print(f"Run {os.path.basename(sql_file_path)}!")
    except Exception as e:
        print(f"Error: {e}")

def db_ops(project_name,directory):
    connection = connect_to_mysql("localhost",3307,"root","",project_name)
    sql_files = glob.glob(os.path.join(directory, "*.sql"))
    for sql_file in sql_files:
        execute_sql_file(connection, sql_file)
    connection.close()