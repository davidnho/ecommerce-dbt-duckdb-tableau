select order_item_id, sales_amount, cost_amount, profit_amount
from {{ ref('fct_sales') }}
where abs(sales_amount - round(unit_price * quantity * (1 - discount_pct), 2)) > 0.01
   or abs(profit_amount - (sales_amount - cost_amount)) > 0.01
   or cost_amount < 0
