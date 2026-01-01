from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from functools import wraps
from models.menu import Table
from models.orders import Order, OrderItem, Receipt
from models.user import User
from db import db
from datetime import datetime, date

cashier_bp = Blueprint('cashier', __name__)

def admin_or_cashier_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin():
            flash('Access denied. Admin/Cashier privileges required.', 'danger')
            return redirect(url_for('waiter.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@cashier_bp.route('/live')
@admin_or_cashier_required
def live():
    return render_template('cashier/live.html')

@cashier_bp.route('/tables')
@admin_or_cashier_required
def tables():
    tables = Table.query.filter_by(is_active=True).order_by(Table.number).all()
    return render_template('cashier/tables.html', tables=tables)

@cashier_bp.route('/tables/<int:table_id>/orders')
@admin_or_cashier_required
def table_orders(table_id):
    table = Table.query.get_or_404(table_id)
    orders = Order.query.filter_by(table_id=table_id).order_by(Order.created_at.desc()).all()
    return render_template('cashier/table_orders.html', table=table, orders=orders)

@cashier_bp.route('/orders/<int:order_id>/update_status', methods=['POST'])
@admin_or_cashier_required
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    new_status = request.form.get('status')
    
    if new_status not in ['PENDING', 'PREPARING', 'READY', 'PAID', 'CANCELLED']:
        flash('Invalid status.', 'danger')
        return redirect(url_for('cashier.tables'))
    
    order.status = new_status
    order.updated_at = datetime.utcnow()
    
    # If marking as PAID, create receipt
    if new_status == 'PAID' and not order.receipt:
        payment_method = request.form.get('payment_method', 'cash')
        receipt = Receipt(
            order_id=order.id,
            total=order.get_total(),
            payment_method=payment_method
        )
        db.session.add(receipt)
    
    db.session.commit()
    flash(f'Order {order_id} status updated to {new_status}.', 'success')
    
    # Redirect back to appropriate page
    if request.referrer:
        return redirect(request.referrer)
    return redirect(url_for('cashier.tables'))

@cashier_bp.route('/orders/<int:order_id>/receipt')
@admin_or_cashier_required
def view_receipt(order_id):
    order = Order.query.get_or_404(order_id)
    if not order.receipt:
        flash('Receipt not found. Order must be marked as PAID first.', 'danger')
        return redirect(url_for('cashier.tables'))
    
    return render_template('cashier/receipt.html', order=order, receipt=order.receipt)

@cashier_bp.route('/api/orders/pending')
@admin_or_cashier_required
def api_pending_orders():
    orders = Order.query.filter(Order.status.in_(['PENDING', 'PREPARING', 'READY'])).order_by(Order.created_at.desc()).all()
    
    orders_data = []
    for order in orders:
        orders_data.append({
            'id': order.id,
            'table_id': order.table_id,
            'table_number': order.table.number,
            'waiter_id': order.waiter_id,
            'waiter_name': order.waiter.username,
            'status': order.status,
            'total': order.get_total(),
            'created_at': order.created_at.isoformat(),
            'items': [{
                'menu_item_name': item.menu_item.name,
                'quantity': item.quantity,
                'unit_price': item.unit_price,
                'subtotal': item.subtotal
            } for item in order.items]
        })
    
    return jsonify(orders_data)

