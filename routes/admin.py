from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from models.user import User
from models.menu import Table, Ingredient, MenuItem, menu_item_ingredients
from models.orders import Order, OrderItem, Receipt
from db import db
from datetime import datetime, date

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin():
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('waiter.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    today = date.today()
    today_orders = Order.query.filter(db.func.date(Order.created_at) == today).all()
    today_revenue = sum(order.get_total() for order in today_orders if order.status == 'PAID')
    
    stats = {
        'today_orders': len(today_orders),
        'today_revenue': today_revenue,
        'pending_orders': Order.query.filter_by(status='PENDING').count(),
        'preparing_orders': Order.query.filter_by(status='PREPARING').count(),
        'total_tables': Table.query.filter_by(is_active=True).count(),
        'total_menu_items': MenuItem.query.filter_by(is_active=True).count()
    }
    
    return render_template('admin/dashboard.html', stats=stats)

# Waiter Management
@admin_bp.route('/waiters')
@admin_required
def waiters():
    waiters = User.query.all()
    return render_template('admin/waiters.html', waiters=waiters)

@admin_bp.route('/waiters/create', methods=['POST'])
@admin_required
def create_waiter():
    username = request.form.get('username')
    password = request.form.get('password')
    role = request.form.get('role', 'waiter')
    
    if not username or not password:
        flash('Username and password are required.', 'danger')
        return redirect(url_for('admin.waiters'))
    
    if User.query.filter_by(username=username).first():
        flash('Username already exists.', 'danger')
        return redirect(url_for('admin.waiters'))
    
    user = User(username=username, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    flash(f'User {username} created successfully.', 'success')
    return redirect(url_for('admin.waiters'))

@admin_bp.route('/waiters/<int:user_id>/edit', methods=['POST'])
@admin_required
def edit_waiter(user_id):
    user = User.query.get_or_404(user_id)
    username = request.form.get('username')
    role = request.form.get('role')
    password = request.form.get('password')
    is_active = request.form.get('is_active') == 'on'
    
    if username and username != user.username:
        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('admin.waiters'))
        user.username = username
    
    if role:
        user.role = role
    
    if password:
        user.set_password(password)
    
    user.is_active = is_active
    db.session.commit()
    flash('User updated successfully.', 'success')
    return redirect(url_for('admin.waiters'))

@admin_bp.route('/waiters/<int:user_id>/delete', methods=['POST'])
@admin_required
def delete_waiter(user_id):
    if user_id == current_user.id:
        flash('Cannot delete your own account.', 'danger')
        return redirect(url_for('admin.waiters'))
    
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully.', 'success')
    return redirect(url_for('admin.waiters'))

# Table Management
@admin_bp.route('/tables')
@admin_required
def tables():
    tables = Table.query.order_by(Table.number).all()
    return render_template('admin/tables.html', tables=tables)

@admin_bp.route('/tables/create', methods=['POST'])
@admin_required
def create_table():
    number = request.form.get('number')
    capacity = request.form.get('capacity', type=int) or 4
    
    if not number:
        flash('Table number is required.', 'danger')
        return redirect(url_for('admin.tables'))
    
    if Table.query.filter_by(number=number).first():
        flash('Table number already exists.', 'danger')
        return redirect(url_for('admin.tables'))
    
    table = Table(number=number, capacity=capacity)
    db.session.add(table)
    db.session.commit()
    flash(f'Table {number} created successfully.', 'success')
    return redirect(url_for('admin.tables'))

@admin_bp.route('/tables/<int:table_id>/edit', methods=['POST'])
@admin_required
def edit_table(table_id):
    table = Table.query.get_or_404(table_id)
    number = request.form.get('number')
    capacity = request.form.get('capacity', type=int) or 4
    is_active = request.form.get('is_active') == 'on'
    
    if number and number != table.number:
        if Table.query.filter_by(number=number).first():
            flash('Table number already exists.', 'danger')
            return redirect(url_for('admin.tables'))
        table.number = number
    
    table.capacity = capacity
    table.is_active = is_active
    db.session.commit()
    flash('Table updated successfully.', 'success')
    return redirect(url_for('admin.tables'))

@admin_bp.route('/tables/<int:table_id>/delete', methods=['POST'])
@admin_required
def delete_table(table_id):
    table = Table.query.get_or_404(table_id)
    db.session.delete(table)
    db.session.commit()
    flash('Table deleted successfully.', 'success')
    return redirect(url_for('admin.tables'))

# Ingredient Management
@admin_bp.route('/ingredients')
@admin_required
def ingredients():
    ingredients = Ingredient.query.order_by(Ingredient.name).all()
    return render_template('admin/ingredients.html', ingredients=ingredients)

@admin_bp.route('/ingredients/create', methods=['POST'])
@admin_required
def create_ingredient():
    name = request.form.get('name')
    unit = request.form.get('unit', 'unit')
    
    if not name:
        flash('Ingredient name is required.', 'danger')
        return redirect(url_for('admin.ingredients'))
    
    if Ingredient.query.filter_by(name=name).first():
        flash('Ingredient already exists.', 'danger')
        return redirect(url_for('admin.ingredients'))
    
    ingredient = Ingredient(name=name, unit=unit)
    db.session.add(ingredient)
    db.session.commit()
    flash(f'Ingredient {name} created successfully.', 'success')
    return redirect(url_for('admin.ingredients'))

@admin_bp.route('/ingredients/<int:ingredient_id>/edit', methods=['POST'])
@admin_required
def edit_ingredient(ingredient_id):
    ingredient = Ingredient.query.get_or_404(ingredient_id)
    name = request.form.get('name')
    unit = request.form.get('unit', 'unit')
    is_active = request.form.get('is_active') == 'on'
    
    if name and name != ingredient.name:
        if Ingredient.query.filter_by(name=name).first():
            flash('Ingredient name already exists.', 'danger')
            return redirect(url_for('admin.ingredients'))
        ingredient.name = name
    
    ingredient.unit = unit
    ingredient.is_active = is_active
    db.session.commit()
    flash('Ingredient updated successfully.', 'success')
    return redirect(url_for('admin.ingredients'))

@admin_bp.route('/ingredients/<int:ingredient_id>/delete', methods=['POST'])
@admin_required
def delete_ingredient(ingredient_id):
    ingredient = Ingredient.query.get_or_404(ingredient_id)
    db.session.delete(ingredient)
    db.session.commit()
    flash('Ingredient deleted successfully.', 'success')
    return redirect(url_for('admin.ingredients'))

# Menu Management
@admin_bp.route('/menu')
@admin_required
def menu():
    menu_items = MenuItem.query.order_by(MenuItem.name).all()
    ingredients = Ingredient.query.filter_by(is_active=True).all()
    return render_template('admin/menu.html', menu_items=menu_items, ingredients=ingredients)

@admin_bp.route('/menu/create', methods=['POST'])
@admin_required
def create_menu_item():
    name = request.form.get('name')
    description = request.form.get('description', '')
    price = request.form.get('price', type=float)
    ingredient_ids = request.form.getlist('ingredient_ids')
    quantities = request.form.getlist('quantities')
    
    if not name or price is None:
        flash('Name and price are required.', 'danger')
        return redirect(url_for('admin.menu'))
    
    menu_item = MenuItem(name=name, description=description, price=price)
    db.session.add(menu_item)
    db.session.flush()  # Get the ID
    
    # Link ingredients
    for ing_id, qty in zip(ingredient_ids, quantities):
        if ing_id and qty:
            stmt = menu_item_ingredients.insert().values(
                menu_item_id=menu_item.id,
                ingredient_id=int(ing_id),
                quantity_needed=float(qty)
            )
            db.session.execute(stmt)
    
    db.session.commit()
    flash(f'Menu item {name} created successfully.', 'success')
    return redirect(url_for('admin.menu'))

@admin_bp.route('/menu/<int:item_id>/edit', methods=['POST'])
@admin_required
def edit_menu_item(item_id):
    menu_item = MenuItem.query.get_or_404(item_id)
    name = request.form.get('name')
    description = request.form.get('description', '')
    price = request.form.get('price', type=float)
    is_active = request.form.get('is_active') == 'on'
    
    if not name or price is None:
        flash('Name and price are required.', 'danger')
        return redirect(url_for('admin.menu'))
    
    menu_item.name = name
    menu_item.description = description
    menu_item.price = price
    menu_item.is_active = is_active
    
    # Update ingredients (remove old, add new)
    db.session.execute(
        menu_item_ingredients.delete().where(menu_item_ingredients.c.menu_item_id == item_id)
    )
    
    ingredient_ids = request.form.getlist('ingredient_ids')
    quantities = request.form.getlist('quantities')
    for ing_id, qty in zip(ingredient_ids, quantities):
        if ing_id and qty:
            stmt = menu_item_ingredients.insert().values(
                menu_item_id=item_id,
                ingredient_id=int(ing_id),
                quantity_needed=float(qty)
            )
            db.session.execute(stmt)
    
    db.session.commit()
    flash('Menu item updated successfully.', 'success')
    return redirect(url_for('admin.menu'))

@admin_bp.route('/menu/<int:item_id>/delete', methods=['POST'])
@admin_required
def delete_menu_item(item_id):
    menu_item = MenuItem.query.get_or_404(item_id)
    db.session.delete(menu_item)
    db.session.commit()
    flash('Menu item deleted successfully.', 'success')
    return redirect(url_for('admin.menu'))

