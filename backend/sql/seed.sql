INSERT INTO products (name,category) VALUES
    ('Ceramic Planter Set',  'Home Decor'),
    ('Linen Cushion Cover',  'Home Decor'),
    ('Steel Water Bottle',   'Kitchen'),
    ('Wooden Serving Tray',  'Kitchen');

INSERT INTO sales (sales_date,product_id,region,units,revenue) VALUES
     -- September, South
    ('2026-09-15', 1, 'South', 120, 3600.00),
    ('2026-09-15', 2, 'South', 100, 1500.00),
    ('2026-09-15', 3, 'South', 150, 1800.00),
    ('2026-09-15', 4, 'South',  80, 2000.00),
    -- October, South (planter drops)
    ('2026-10-15', 1, 'South',  90, 2700.00),
    ('2026-10-15', 2, 'South',  95, 1425.00),
    ('2026-10-15', 3, 'South', 155, 1860.00),
    ('2026-10-15', 4, 'South',  82, 2050.00),
    -- September, North
    ('2026-09-15', 1, 'North', 110, 3300.00),
    ('2026-09-15', 2, 'North',  90, 1350.00),
    ('2026-09-15', 3, 'North', 140, 1680.00),
    ('2026-09-15', 4, 'North',  75, 1875.00),
    -- October, North (normal)
    ('2026-10-15', 1, 'North', 115, 3450.00),
    ('2026-10-15', 2, 'North',  92, 1380.00),
    ('2026-10-15', 3, 'North', 145, 1740.00),
    ('2026-10-15', 4, 'North',  78, 1950.00);