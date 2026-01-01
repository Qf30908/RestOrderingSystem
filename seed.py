from db import db
from models.user import User
from models.menu import Table, Ingredient, MenuItem, menu_item_ingredients

def seed_database():
    # Check if admin user exists
    if User.query.filter_by(username='admin').first():
        print("Database already seeded.")
        return
    
    # Create default admin user
    admin = User(username='admin', role='admin')
    admin.set_password('admin123')
    db.session.add(admin)
    
    # Create sample waiter
    waiter = User(username='waiter1', role='waiter')
    waiter.set_password('waiter123')
    db.session.add(waiter)
    
    # Create sample tables
    for i in range(1, 11):
        table = Table(number=f'T{i}', capacity=4)
        db.session.add(table)
    
    # Create sample ingredients
    ingredients_data = [
        ('Beef Patty', 'unit'),
        ('Bun', 'unit'),
        ('Lettuce', 'kg'),
        ('Tomato', 'kg'),
        ('Cheese', 'kg'),
        ('Onion', 'kg'),
        ('Fries', 'kg'),
        ('Chicken Breast', 'unit'),
        ('Bread', 'unit'),
        ('Mayonnaise', 'liter')
    ]
    
    ingredients = {}
    for name, unit in ingredients_data:
        ing = Ingredient(name=name, unit=unit)
        db.session.add(ing)
        db.session.flush()
        ingredients[name] = ing
    
    # Create sample menu items
    menu_items_data = [
        ('Classic Burger', 'Juicy beef patty with fresh vegetables', 8.99, ['Beef Patty', 'Bun', 'Lettuce', 'Tomato', 'Cheese', 'Onion']),
        ('Cheese Burger', 'Classic burger with extra cheese', 9.99, ['Beef Patty', 'Bun', 'Cheese', 'Lettuce', 'Tomato']),
        ('Chicken Burger', 'Grilled chicken breast burger', 7.99, ['Chicken Breast', 'Bun', 'Lettuce', 'Tomato', 'Mayonnaise']),
        ('French Fries', 'Crispy golden fries', 3.99, ['Fries']),
        ('Onion Rings', 'Crispy onion rings', 4.99, ['Onion']),
        ('Soft Drink', 'Refreshing soft drink', 2.49, []),
        ('Water', 'Bottled water', 1.99, []),
    ]
    
    for name, description, price, ing_names in menu_items_data:
        menu_item = MenuItem(name=name, description=description, price=price)
        db.session.add(menu_item)
        db.session.flush()
        
        # Link ingredients (1 unit each by default)
        for ing_name in ing_names:
            if ing_name in ingredients:
                stmt = menu_item_ingredients.insert().values(
                    menu_item_id=menu_item.id,
                    ingredient_id=ingredients[ing_name].id,
                    quantity_needed=1.0
                )
                db.session.execute(stmt)
    
    db.session.commit()
    print("Database seeded successfully!")
    print("Default admin: username='admin', password='admin123'")
    print("Default waiter: username='waiter1', password='waiter123'")

