{% snapshot snap_customers %}
{{ config(target_schema='silver', unique_key='customer_id', strategy='check', check_cols=['first_name', 'last_name', 'email', 'city', 'region', 'segment']) }}
select * from {{ ref('stg_customers') }}
{% endsnapshot %}
