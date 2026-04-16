import mysql.connector

db_config = {
    'host': 'localhost',
    'user': 'dbst_253_04',
    'password': 'f74b6dd9a6',
    'database': 'ftb_st_253_04',
    'charset': 'utf8mb4'
}

items_per_page = 5

try:
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()

    # Получаем общее количество записей
    cursor.execute("SELECT COUNT(*) FROM aircraft")
    total_items = cursor.fetchone()[0]
    total_pages = (total_items + items_per_page - 1) // items_per_page

    print(f"Общее количество записей: {total_items}")
    print(f"Общее количество страниц: {total_pages}\n")

    # Пагинация
    for i in range(total_pages):
        offset = i * items_per_page
        cursor.execute(
            "SELECT * FROM aircraft ORDER BY aircraft_id LIMIT %s OFFSET %s",
            (items_per_page, offset)
        )
        results = cursor.fetchall()
        print(f"Страница {i + 1}:")
        for row in results:
            print(row)
        print()

except mysql.connector.Error as err:
    print(f"Ошибка базы данных: {err}")
finally:
    if cursor:
        cursor.close()
    if conn:
        conn.close()


