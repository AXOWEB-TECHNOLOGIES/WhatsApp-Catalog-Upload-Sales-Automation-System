-- Drop tables if they exist to allow clean migrations/initializations
DROP TABLE IF EXISTS logs;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS leads;

-- Leads table
CREATE TABLE leads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT UNIQUE NOT NULL,
    status TEXT DEFAULT 'new',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Products table
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    price REAL NOT NULL,
    stock INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Orders table
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    lead_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    status TEXT DEFAULT 'pending', -- pending, paid, shipped, cancelled
    total_amount REAL NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lead_id) REFERENCES leads (id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE RESTRICT
);

-- Message logs table
CREATE TABLE logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    direction TEXT NOT NULL, -- inbound / outbound
    phone TEXT NOT NULL,
    message TEXT,
    status TEXT NOT NULL, -- success / failed
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Seed initial products
INSERT INTO products (name, description, price, stock) VALUES
('Wireless Headphones', 'Premium noise-canceling over-ear wireless headphones.', 50.00, 10),
('Mechanical Keyboard', 'RGB backlit mechanical keyboard with tactile blue switches.', 80.00, 5),
('Smart Watch', 'Elegant smartwatch with fitness tracking and heart rate monitoring.', 120.00, 3);
