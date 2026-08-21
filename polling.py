from warehouse import get_warehouse_inventory
from database import get_connection, create_table


def sync_inventory():

    warehouse_inventory = get_warehouse_inventory()

    connection = get_connection()
    cursor = connection.cursor()

    for product in warehouse_inventory:

        cursor.execute(
            """
            INSERT OR REPLACE INTO products (id, name, stock)
            VALUES (?, ?, ?)
            """,
            (
                product["id"],
                product["name"],
                product["stock"]
            )
        )

    connection.commit()
    connection.close()

    print("Inventory synchronized.")


def start_polling():

    create_table()

    while True:

        sync_inventory()

        print("Waiting five minutes...")

        # 10 seconds for development/testing
        # Change to 300 before final submission
        import time
        time.sleep(10)


if __name__ == "__main__":
    start_polling()