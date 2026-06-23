from db.connection import get_db_connection

class ProductService:
    @staticmethod
    def get_all_products() -> list[dict]:
        """Fetch all products in the catalog."""
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM products ORDER BY id ASC")
            return [dict(row) for row in cursor.fetchall()]

    @staticmethod
    def get_product_by_id(product_id: int) -> dict | None:
        """Fetch product details by product ID."""
        with get_db_connection() as conn:
            cursor = conn.execute("SELECT * FROM products WHERE id = ?", (product_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    @staticmethod
    def check_stock(product_id: int) -> int:
        """Get the current stock quantity for a product."""
        product = ProductService.get_product_by_id(product_id)
        return product["stock"] if product else 0

    @staticmethod
    def adjust_stock(product_id: int, quantity_change: int) -> bool:
        """
        Adjust stock of a product.
        quantity_change can be negative (e.g. -1 for order creation) or positive.
        """
        with get_db_connection() as conn:
            # Check current stock
            cursor = conn.execute("SELECT stock FROM products WHERE id = ?", (product_id,))
            row = cursor.fetchone()
            if not row:
                return False
                
            new_stock = row["stock"] + quantity_change
            if new_stock < 0:
                return False # Cannot reduce stock below zero
                
            conn.execute(
                "UPDATE products SET stock = ? WHERE id = ?",
                (new_stock, product_id)
            )
            conn.commit()
            return True
