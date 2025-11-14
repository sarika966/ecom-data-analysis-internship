WITH product_orders AS (
    SELECT DISTINCT oi.order_id
    FROM order_items oi
    JOIN products p ON p.product_id = oi.product_id
)
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS customer_full_name,
    SUM(o.total_amount) AS total_spent
FROM customers c
JOIN orders o ON o.customer_id = c.customer_id
JOIN product_orders po ON po.order_id = o.order_id
GROUP BY c.customer_id, customer_full_name
ORDER BY total_spent DESC
LIMIT 5;
