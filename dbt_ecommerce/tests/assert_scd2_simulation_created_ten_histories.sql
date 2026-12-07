with changed_customers as (
    select customer_id
    from {{ ref('dim_customers') }}
    group by customer_id
    having count(*) > 1
)
select count(*) as changed_customer_count
from changed_customers
having count(*) <> 10
