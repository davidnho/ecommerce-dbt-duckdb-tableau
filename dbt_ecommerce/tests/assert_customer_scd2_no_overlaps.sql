select a.customer_id, a.customer_version_key, b.customer_version_key
from {{ ref('dim_customers') }} a
join {{ ref('dim_customers') }} b
  on a.customer_id = b.customer_id
 and a.customer_version_key < b.customer_version_key
 and a.valid_from < coalesce(b.valid_to, timestamp '9999-12-31 00:00:00')
 and b.valid_from < coalesce(a.valid_to, timestamp '9999-12-31 00:00:00')
