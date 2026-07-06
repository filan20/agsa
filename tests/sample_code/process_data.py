# Inefficient python code with N+1 and nested loops

def process_billing_records():
    # Fetch all billing categories
    categories = db.execute("SELECT id, name FROM categories WHERE active = 1")
    billing_data = []

    for cat in categories:
        # N+1 Query: fetching items in loop
        items = db.execute(f"SELECT id, title, price FROM billing_items WHERE category_id = {cat['id']}")
        
        for item in items:
            # Level 2 loop
            transactions = db.execute(f"SELECT id, amount, status FROM transactions WHERE item_id = {item['id']}")
            
            for tx in transactions:
                # Level 3 loop: EXCESSIVE_NESTED_LOOP
                if tx['status'] == 'failed' and tx['amount'] > 1000:
                    billing_data.append({
                        "category": cat['name'],
                        "item": item['title'],
                        "tx_id": tx['id'],
                        "price": item['price']
                    })
                    
    return billing_data
