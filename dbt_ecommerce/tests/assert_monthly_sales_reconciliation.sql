with expected as (
    select date_trunc('month', order_date)::date as sales_month, channel,
           sum(sales_amount) as revenue, sum(cost_amount) as cost,
           sum(profit_amount) as profit, sum(quantity) as units_sold,
           count(distinct order_id) as orders
    from {{ ref('fct_sales') }}
    group by 1, 2
),
actual as (
    select sales_month, channel, revenue, cost, profit, units_sold, orders
    from {{ ref('mart_monthly_sales') }}
)
select coalesce(e.sales_month, a.sales_month) as sales_month,
       coalesce(e.channel, a.channel) as channel
from expected e
full outer join actual a using (sales_month, channel)
where e.sales_month is null or a.sales_month is null
   or abs(e.revenue - a.revenue) > 0.01
   or abs(e.cost - a.cost) > 0.01
   or abs(e.profit - a.profit) > 0.01
   or e.units_sold <> a.units_sold
   or e.orders <> a.orders
