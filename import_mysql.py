import pymysql
import getpass
import re

HOST = "lamo-mysql-lamo2026-af4f.a.aivencloud.com"
PORT = 13119
USER = "avnadmin"
DATABASE = "defaultdb"

SQL_FILE = "lamo_project.sql"
CA_FILE = "ca.pem"


def split_sql_statements(sql):
    """
    Split SQL statements while keeping quoted strings intact.
    """
    statements = []
    current = []
    in_single = False
    in_double = False
    escape = False

    for char in sql:
        if escape:
            current.append(char)
            escape = False
            continue

        if char == "\\":
            current.append(char)
            escape = True
            continue

        if char == "'" and not in_double:
            in_single = not in_single

        elif char == '"' and not in_single:
            in_double = not in_double

        if char == ";" and not in_single and not in_double:
            statement = "".join(current).strip()

            if statement:
                statements.append(statement)

            current = []
        else:
            current.append(char)

    remaining = "".join(current).strip()

    if remaining:
        statements.append(remaining)

    return statements


password = getpass.getpass("Enter your Aiven MySQL password: ")

print("\nConnecting to Aiven MySQL...")

connection = pymysql.connect(
    host=HOST,
    port=PORT,
    user=USER,
    password=password,
    database=DATABASE,
    charset="utf8mb4",
    ssl={
        "ca": CA_FILE
    },
    autocommit=False
)

print("Connected successfully.")

try:
    with open(SQL_FILE, "r", encoding="utf-8") as file:
        sql = file.read()

    statements = split_sql_statements(sql)

    print(f"Found {len(statements)} SQL statements.")
    print("Importing database...\n")

    with connection.cursor() as cursor:

        for index, statement in enumerate(statements, start=1):

            statement = statement.strip()

            if not statement:
                continue

            try:
                cursor.execute(statement)

                print(
                    f"[{index}/{len(statements)}] "
                    "Imported successfully"
                )

            except Exception as error:
                print(
                    f"\nERROR at statement {index}:"
                )
                print(error)
                print("\nStatement:")
                print(statement[:500])

                raise

    connection.commit()

    print("\n===================================")
    print("DATABASE IMPORT COMPLETED!")
    print("===================================")

except Exception:
    connection.rollback()
    print("\nImport failed. Changes were rolled back.")
    raise

finally:
    connection.close()