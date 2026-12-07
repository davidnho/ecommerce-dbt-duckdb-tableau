import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dbt_ecommerce' / 'seeds'
RNG = random.Random(20261207)


def write_csv(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f'{name}.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f'{name}: {len(rows)} rows')


def main():
    regions = ['NCR', 'Central Luzon', 'CALABARZON', 'Central Visayas', 'Davao']
    customers = []
    for i in range(1, 251):
        created = date(2024, 1, 1) + timedelta(days=RNG.randint(0, 364))
        customers.append({'customer_id': i, 'first_name': f'Customer{i:03}', 'last_name': f'Family{i:03}',
                          'email': f'customer{i:03}@example.test',
                          'city': RNG.choice(['Manila', 'Quezon City', 'San Fernando', 'Cebu City', 'Davao City']),
                          'region': RNG.choice(regions), 'segment': RNG.choice(['Consumer', 'Corporate', 'Small Business']),
                          'created_at': f'{created} 08:00:00', 'updated_at': f'{created} 08:00:00'})

    categories = {'Electronics': ['Audio', 'Computers', 'Accessories'], 'Home': ['Kitchen', 'Furniture'],
                  'Office': ['Supplies', 'Stationery']}
    products = []
    for i in range(1, 61):
        category = RNG.choice(list(categories))
        price = round(RNG.uniform(150, 35000), 2)
        products.append({'product_id': i, 'product_name': f'{category} Product {i:03}', 'category': category,
                         'subcategory': RNG.choice(categories[category]), 'unit_price': price,
                         'unit_cost': round(price * RNG.uniform(.45, .78), 2), 'is_active': True})

    orders, items, payments = [], [], []
    start = date(2025, 1, 1)
    for order_id in range(1, 1801):
        order_date = start + timedelta(days=RNG.randint(0, 699))
        status = RNG.choices(['completed', 'shipped', 'cancelled'], [78, 17, 5])[0]
        orders.append({'order_id': order_id, 'customer_id': RNG.randint(1, 250), 'order_date': str(order_date),
                       'channel': RNG.choice(['Online', 'Marketplace', 'Retail']), 'status': status,
                       'updated_at': f'{order_date} 12:00:00'})
        order_total = 0.0
        for line_no, product in enumerate(RNG.sample(products, RNG.randint(1, 4)), 1):
            quantity = RNG.randint(1, 5)
            discount = RNG.choice([0, 0, .05, .10, .15])
            line_total = round(product['unit_price'] * quantity * (1 - discount), 2)
            order_total += line_total
            items.append({'order_item_id': order_id * 10 + line_no, 'order_id': order_id,
                          'product_id': product['product_id'], 'quantity': quantity, 'discount_pct': discount,
                          'unit_price': product['unit_price'], 'line_total': line_total})
        payments.append({'payment_id': order_id, 'order_id': order_id, 'payment_date': str(order_date),
                         'payment_method': RNG.choice(['Card', 'E-wallet', 'Bank Transfer', 'COD']),
                         'amount': round(order_total, 2), 'payment_status': 'paid' if status != 'cancelled' else 'void'})

    for name, rows in [('raw_customers', customers), ('raw_products', products), ('raw_orders', orders),
                       ('raw_order_items', items), ('raw_payments', payments)]:
        write_csv(name, rows)

    parser = argparse.ArgumentParser(description='Generate deterministic e-commerce source data.')
    parser.add_argument('--simulate-customer-changes', action='store_true', help='Apply effective-dated changes to 10 customers for SCD Type 2 testing.')
    args = parser.parse_args()
    if args.simulate_customer_changes:
        path = OUT / 'raw_customers.csv'
        with path.open('r', newline='', encoding='utf-8') as handle:
            rows = list(csv.DictReader(handle))
        for row in rows[:10]:
            row['city'] = 'Quezon City' if row['city'] != 'Quezon City' else 'Manila'
            row['region'] = 'NCR'
            row['segment'] = 'Corporate' if row['segment'] != 'Corporate' else 'Small Business'
            row['updated_at'] = '2026-01-01 00:00:00'
        with path.open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
        print('Applied effective-dated changes to 10 customers for SCD Type 2 validation.')


if __name__ == '__main__':
    main()
