DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS products;

CREATE TABLE products (
    id    SERIAL PRIMARY KEY,
    name  TEXT NOT NULL,
    category TEXT NOT NULL

);


CREATE TABLE sales(
    id SERIAL PRIMARY KEY,
    sales_date DATE NOT NULL,
    product_id INTEGER NOT NULL REFERENCES products(id),
    region TEXT NOT NULL,
    units INTEGER NOT NULL,
    revenue NUMERIC(10,2) NOT NULL
);