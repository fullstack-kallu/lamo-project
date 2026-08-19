import pymysql

# Local MySQL connection
connection = pymysql.connect(
    host="127.0.0.1",
    port=3306,
    user="root",
    password="",
    database="lamo_project",
    charset="utf8mb4"
)

output_file = "lamo_project.sql"

try:
    with connection.cursor() as cursor:

        # Get all tables
        cursor.execute("SHOW TABLES")
        tables = [row[0] for row in cursor.fetchall()]

        with open(output_file, "w", encoding="utf-8") as f:

            f.write("-- LAMO MySQL Database Backup\n")
            f.write("-- Generated using PyMySQL\n\n")

            f.write("SET FOREIGN_KEY_CHECKS=0;\n\n")

            for table in tables:
                print(f"Exporting: {table}")

                # Table structure
                cursor.execute(f"SHOW CREATE TABLE `{table}`")
                create_result = cursor.fetchone()

                create_statement = create_result[1]

                f.write(f"\n-- Table: {table}\n")
                f.write(f"DROP TABLE IF EXISTS `{table}`;\n")
                f.write(create_statement + ";\n\n")

                # Table data
                cursor.execute(f"SELECT * FROM `{table}`")
                rows = cursor.fetchall()

                if rows:
                    # Get column names
                    columns = [desc[0] for desc in cursor.description]

                    column_names = ", ".join(
                        f"`{column}`" for column in columns
                    )

                    for row in rows:
                        values = []

                        for value in row:

                            if value is None:
                                values.append("NULL")

                            elif isinstance(value, bytes):
                                values.append(
                                    "X'" + value.hex() + "'"
                                )

                            else:
                                escaped = connection.escape(value)
                                values.append(escaped)

                        value_string = ", ".join(values)

                        f.write(
                            f"INSERT INTO `{table}` "
                            f"({column_names}) VALUES "
                            f"({value_string});\n"
                        )

                    f.write("\n")

            f.write("SET FOREIGN_KEY_CHECKS=1;\n")

    print("\n===================================")
    print("Database export completed!")
    print(f"File created: {output_file}")
    print("===================================")

finally:
    connection.close()