SELECT device_id,
       COUNT(DISTINCT customer) AS customer_count,
       GROUP_CONCAT(DISTINCT customer) AS customers
FROM transactions
WHERE device_id IS NOT NULL AND TRIM(device_id) <> ''
GROUP BY device_id
HAVING COUNT(DISTINCT customer) > 1
ORDER BY customer_count DESC, device_id;
