with order_sales as (
    select o.order_id, sum(i.line_total) as expected_amount
    from {{ ref('stg_orders') }} o
    join {{ ref('stg_order_items') }} i using (order_id)
    where o.status = 'completed'
    group by o.order_id
)
select s.order_id, s.expected_amount, p.amount as paid_amount
from order_sales s
join {{ ref('stg_payments') }} p using (order_id)
where p.payment_status <> 'paid'
   or abs(s.expected_amount - p.amount) > 0.01
