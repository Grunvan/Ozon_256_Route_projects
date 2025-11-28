-- 1. Количество пользователей без заказов
SELECT COUNT(*) AS users_without_orders
FROM users
WHERE id NOT IN (SELECT DISTINCT user_id FROM orders);

-- 2. Сумма заказов по пользователям
SELECT 
    u.name AS user_name,
    COALESCE(SUM(o.sum), 0) AS total_order_amount
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.name
ORDER BY total_order_amount DESC;

-- 3. Топ-3 товара по количеству продаж после 31 июля 2025 года
SELECT 
    p.name AS product_name,
    SUM(oi.quantity) AS sales_count
FROM products p
JOIN orders_items oi ON p.id = oi.product_id
JOIN orders o ON oi.order_id = o.id
WHERE o.created_date > '2025-07-31'
GROUP BY p.id, p.name
ORDER BY sales_count DESC
LIMIT 3;