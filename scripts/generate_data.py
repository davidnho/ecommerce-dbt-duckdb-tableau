import csv, random
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dbt_ecommerce' / 'seeds'
R = random.Random(20261207)

def write(name, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / (name + '.csv')).open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    print(f'{name}: {len(rows)} rows')

def main():
    regions = ['NCR','Central Luzon','CALABARZON','Central Visayas','Davao']
    customers=[]
    for i in range(1,251):
        d=date(2024,1,1)+timedelta(days=R.randint(0,650))
        customers.append(dict(customer_id=i, first_name=f'Customer{i:03}', last_name=f'Family{i:03}', email=f'customer{i:03}@example.test', city=R.choice(['Manila','Quezon City','San Fernando','Cebu City','Davao City']), region=R.choice(regions), segment=R.choice(['Consumer','Corporate','Small Business']), created_at=f'{d} 08:00:00', updated_at=f'{d} 08:00:00'))
    products=[]
    cats={'Electronics':['Audio','Computers','Accessories'],'Home':['Kitchen','Furniture'],'Office':['Supplies','Stationery']}
    for i in range(1,61):
        c=R.choice(list(cats)); price=round(R.uniform(150,35000),2)
        products.append(dict(product_id=i,product_name=f'{c} Product {i:03}',category=c,subcategory=R.choice(cats[c]),unit_price=price,unit_cost=round(price*R.uniform(.45,.78),2),is_active=True))
    orders=[]; lines=[]; payments=[]; start=date(2025,1,1)
    for oid in range(1,1801):
        od=start+timedelta(days=R.randint(0,699)); status=R.choices(['completed','shipped','cancelled'],[78,17,5])[0]
        orders.append(dict(order_id=oid,customer_id=R.randint(1,250),order_date=str(od),channel=R.choice(['Online','Marketplace','Retail']),status=status,updated_at=f'{od} 12:00:00'))
        total=0
        for n,p in enumerate(R.sample(products,R.randint(1,4)),1):
            q=R.randint(1,5); disc=R.choice([0,0,.05,.10,.15]); amount=round(p['unit_price']*q*(1-disc),2); total+=amount
            lines.append(dict(order_item_id=oid*10+n,order_id=oid,product_id=p['product_id'],quantity=q,discount_pct=disc,unit_price=p['unit_price'],line_total=amount))
        payments.append(dict(payment_id=oid,order_id=oid,payment_date=str(od),payment_method=R.choice(['Card','E-wallet','Bank Transfer','COD']),amount=round(total,2),payment_status='paid' if status!='cancelled' else 'void'))
    for name,rows in [('raw_customers',customers),('raw_products',products),('raw_orders',orders),('raw_order_items',lines),('raw_payments',payments)]: write(name,rows)

if __name__ == '__main__': main()
