from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models.menu import Table, MenuItem
from models.orders import Order, OrderItem
from db import db
from sio import socketio
from datetime import datetime

waiter_bp = Blueprint('waiter', __name__)

@waiter_bp.route('/dashboard')
@login_required
def dashboard():
    tables = Table.query.filter_by(is_active=True).order_by(Table.number).all()
    return render_template('waiter/dashboard.html', tables=tables)

@waiter_bp.route('/table/<int:table_id>/order')
@login_required
def table_order(table_id):
    table = Table.query.get_or_404(table_id)
    menu_items = MenuItem.query.filter_by(is_active=True).order_by(MenuItem.name).all()
    
    # Get current open orders for this table
    open_orders = Order.query.filter_by(
        table_id=table_id,
        waiter_id=current_user.id
    ).filter(Order.status.in_(['PENDING', 'PREPARING', 'READY'])).order_by(Order.created_at.desc()).all()
    
    return render_template('waiter/table_order.html', table=table, menu_items=menu_items, open_orders=open_orders)

@waiter_bp.route('/table/<int:table_id>/order/submit', methods=['POST'])
@login_required
def submit_order(table_id):
    table = Table.query.get_or_404(table_id)
    data = request.get_json()
    
    if not data or 'items' not in data or len(data['items']) == 0:
        return jsonify({'success': False, 'message': 'No items in order'}), 400
    
    # Create order
    order = Order(table_id=table_id, waiter_id=current_user.id, status='PENDING')
    db.session.add(order)
    db.session.flush()  # Get order ID
    
    # Add order items
    for item_data in data['items']:
        menu_item = MenuItem.query.get(item_data['menu_item_id'])
        if not menu_item or not menu_item.is_active:
            continue
        
        quantity = int(item_data.get('quantity', 1))
        unit_price = menu_item.price
        subtotal = unit_price * quantity
        
        order_item = OrderItem(
            order_id=order.id,
            menu_item_id=menu_item.id,
            quantity=quantity,
            unit_price=unit_price,
            subtotal=subtotal
        )
        db.session.add(order_item)
    
    db.session.commit()
    
    # Emit socket event for real-time update
    order_data = {
        'id': order.id,
        'table_id': order.table_id,
        'table_number': table.number,
        'waiter_id': order.waiter_id,
        'waiter_name': current_user.username,
        'status': order.status,
        'total': order.get_total(),
        'created_at': order.created_at.isoformat(),
        'items': [{
            'menu_item_name': item.menu_item.name,
            'quantity': item.quantity,
            'unit_price': item.unit_price,
            'subtotal': item.subtotal
        } for item in order.items]
    }
    
    socketio.emit('new_order', order_data, namespace='/')
    
    return jsonify({'success': True, 'message': 'Order submitted successfully', 'order_id': order.id})

