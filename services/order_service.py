from db.connection import get_db_connection
from services.product_service import ProductService
from services.lead_service import LeadService

class OrderService:
    @staticmethod
    def get_all_orders() -> list[dict]:
        """Fetch all orders from the database."""
        query = """
            SELECT o.*, l.name as lead_name, l.phone as lead_phone, p.name as product_name 
            FROM orders o
            JOIN leads l ON o.lead_id = l.id
            JOIN products p ON o.product_id = p.id
            ORDER BY o.id DESC
        """
        with get_db_connection() as conn:
            cursor = conn.execute(query)
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_order_by_id(order_id: int) -> dict | None:
        """Fetch an order by its ID."""
        query = """
            SELECT o.*, l.name as lead_name, l.phone as lead_phone, p.name as product_name 
            FROM orders o
            JOIN leads l ON o.lead_id = l.id
            JOIN products p ON o.product_id = p.id
            WHERE o.id = ?
        """
        with get_db_connection() as conn:
            cursor = conn.execute(query, (order_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def get_latest_order_by_phone(phone: str) -> dict | None:
        """Fetch the most recent order associated with a phone number."""
        query = """
            SELECT o.*, l.name as lead_name, l.phone as lead_phone, p.name as product_name 
            FROM orders o
            JOIN leads l ON o.lead_id = l.id
            JOIN products p ON o.product_id = p.id
            WHERE l.phone = ?
            ORDER BY o.id DESC LIMIT 1
        """
        with get_db_connection() as conn:
            cursor = conn.execute(query, (phone,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def create_order(lead_id: int, product_id: int) -> dict:
        """
        Create a new order for a lead.
        Reduces stock of product by 1 in a transaction.
        Raises ValueError if lead or product doesn't exist, or if product is out of stock.
        """
        lead = LeadService.get_lead_by_id(lead_id)
        if not lead:
            raise ValueError("Lead does not exist")

        product = ProductService.get_product_by_id(product_id)
        if not product:
            raise ValueError("Product does not exist")

        if product["stock"] <= 0:
            raise ValueError("Product is out of stock")

        with get_db_connection() as conn:
            # Re-check stock in transaction for race conditions
            cursor = conn.execute("SELECT stock, price FROM products WHERE id = ?", (product_id,))
            prod_row = cursor.fetchone()
            if not prod_row or prod_row["stock"] <= 0:
                raise ValueError("Product is out of stock")

            # Update stock
            conn.execute(
                "UPDATE products SET stock = stock - 1 WHERE id = ?",
                (product_id,)
            )

            # Insert order
            cursor = conn.execute(
                "INSERT INTO orders (lead_id, product_id, total_amount, status) VALUES (?, ?, ?, ?)",
                (lead_id, product_id, prod_row["price"], "pending")
            )
            order_id = cursor.lastrowid
            conn.commit()

        # Update lead status to 'converted' on order
        LeadService.update_lead_status(lead_id, "converted")

        return OrderService.get_order_by_id(order_id)

    @staticmethod
    def update_order_status(order_id: int, status: str) -> bool:
        """Update the status of an order."""
        with get_db_connection() as conn:
            cursor = conn.execute(
                "UPDATE orders SET status = ? WHERE id = ?",
                (status, order_id)
            )
            conn.commit()
            return cursor.rowcount > 0
