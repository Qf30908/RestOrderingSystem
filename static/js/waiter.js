let cart = [];

function addToCart(itemId, itemName, itemPrice) {
    const qtyInput = document.getElementById('qty_' + itemId);
    const quantity = parseInt(qtyInput.value) || 1;
    
    const existingItem = cart.find(item => item.menu_item_id === itemId);
    if (existingItem) {
        existingItem.quantity += quantity;
    } else {
        cart.push({
            menu_item_id: itemId,
            name: itemName,
            price: itemPrice,
            quantity: quantity
        });
    }
    
    updateCartDisplay();
    qtyInput.value = 1;
}

function removeFromCart(index) {
    cart.splice(index, 1);
    updateCartDisplay();
}

function updateCartDisplay() {
    const cartContainer = document.getElementById('cartItems');
    const totalElement = document.getElementById('cartTotal');
    const submitBtn = document.getElementById('submitOrderBtn');
    
    if (cart.length === 0) {
        cartContainer.innerHTML = '<p class="text-muted">Cart is empty</p>';
        totalElement.textContent = '$0.00';
        submitBtn.disabled = true;
        return;
    }
    
    let html = '';
    let total = 0;
    
    cart.forEach((item, index) => {
        const subtotal = item.price * item.quantity;
        total += subtotal;
        html += `
            <div class="d-flex justify-content-between align-items-center mb-2">
                <div>
                    <strong>${item.name}</strong><br>
                    <small class="text-muted">${item.quantity} x $${item.price.toFixed(2)} = $${subtotal.toFixed(2)}</small>
                </div>
                <button class="btn btn-sm btn-outline-danger" onclick="removeFromCart(${index})">
                    <i class="bi bi-trash"></i>
                </button>
            </div>
        `;
    });
    
    cartContainer.innerHTML = html;
    totalElement.textContent = '$' + total.toFixed(2);
    submitBtn.disabled = false;
}

function submitOrder() {
    if (cart.length === 0) {
        alert('Cart is empty!');
        return;
    }
    
    const orderData = {
        items: cart.map(item => ({
            menu_item_id: item.menu_item_id,
            quantity: item.quantity
        }))
    };
    
    fetch(`/waiter/table/${tableId}/order/submit`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(orderData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert('Order submitted successfully!');
            cart = [];
            updateCartDisplay();
            location.reload();
        } else {
            alert('Error: ' + data.message);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error submitting order. Please try again.');
    });
}

