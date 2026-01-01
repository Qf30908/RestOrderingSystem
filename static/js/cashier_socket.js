const socket = io();

let orders = [];

socket.on('connect', function() {
    console.log('Connected to server');
    loadPendingOrders();
});

socket.on('new_order', function(orderData) {
    console.log('New order received:', orderData);
    
    // Play notification sound (optional)
    playNotificationSound();
    
    // Add to orders array if not already present
    const existingIndex = orders.findIndex(o => o.id === orderData.id);
    if (existingIndex === -1) {
        orders.unshift(orderData);
    } else {
        orders[existingIndex] = orderData;
    }
    
    displayOrders();
    showNotification('New order received from Table ' + orderData.table_number);
});

function loadPendingOrders() {
    fetch('/cashier/api/orders/pending')
        .then(response => response.json())
        .then(data => {
            orders = data;
            displayOrders();
        })
        .catch(error => {
            console.error('Error loading orders:', error);
        });
}

function displayOrders() {
    const container = document.getElementById('ordersContainer');
    const noOrders = document.getElementById('noOrders');
    
    if (orders.length === 0) {
        container.style.display = 'none';
        noOrders.style.display = 'block';
        return;
    }
    
    container.style.display = 'flex';
    noOrders.style.display = 'none';
    
    let html = '';
    
    orders.forEach(order => {
        const statusClass = 'status-' + order.status.toLowerCase();
        const statusBadgeClass = {
            'PENDING': 'warning',
            'PREPARING': 'info',
            'READY': 'success',
            'PAID': 'primary',
            'CANCELLED': 'secondary'
        }[order.status] || 'secondary';
        
        const createdDate = new Date(order.created_at);
        const timeStr = createdDate.toLocaleTimeString();
        
        html += `
            <div class="col-md-6 col-lg-4">
                <div class="card order-card ${statusClass} mb-3">
                    <div class="card-header d-flex justify-content-between align-items-center">
                        <strong>Order #${order.id}</strong>
                        <span class="badge bg-${statusBadgeClass}">${order.status}</span>
                    </div>
                    <div class="card-body">
                        <p><strong>Table:</strong> ${order.table_number}</p>
                        <p><strong>Waiter:</strong> ${order.waiter_name}</p>
                        <p><strong>Time:</strong> ${timeStr}</p>
                        <hr>
                        <h6>Items:</h6>
                        <ul class="list-unstyled">
                            ${order.items.map(item => `
                                <li>${item.quantity}x ${item.menu_item_name} - $${item.subtotal.toFixed(2)}</li>
                            `).join('')}
                        </ul>
                        <hr>
                        <div class="d-flex justify-content-between align-items-center">
                            <strong>Total: $${order.total.toFixed(2)}</strong>
                            <a href="/cashier/tables/${order.table_id}/orders" class="btn btn-sm btn-primary">View Details</a>
                        </div>
                    </div>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

function playNotificationSound() {
    // Create a simple beep sound
    const audioContext = new (window.AudioContext || window.webkitAudioContext)();
    const oscillator = audioContext.createOscillator();
    const gainNode = audioContext.createGain();
    
    oscillator.connect(gainNode);
    gainNode.connect(audioContext.destination);
    
    oscillator.frequency.value = 800;
    oscillator.type = 'sine';
    
    gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
    gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.2);
    
    oscillator.start(audioContext.currentTime);
    oscillator.stop(audioContext.currentTime + 0.2);
}

function showNotification(message) {
    // Create a toast notification
    const toast = document.createElement('div');
    toast.className = 'alert alert-info alert-dismissible fade show position-fixed top-0 end-0 m-3';
    toast.style.zIndex = '9999';
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 5000);
}

// Refresh orders every 30 seconds as backup
setInterval(loadPendingOrders, 30000);

