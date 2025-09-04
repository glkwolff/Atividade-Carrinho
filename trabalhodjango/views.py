from django.shortcuts import render, get_object_or_404, redirect
from django.views.decorators.http import require_POST
from .models import Product
from decimal import Decimal

def product_list(request):
    latest_product_list = Product.objects.order_by("-pub_date")[:5]
    context = {"latest_product_list": latest_product_list}
    return render(request, "store/index.html", context)


def product_detail(request, product_id):
    product = get_object_or_404(Product, pk=product_id)
    return render(request, "store/detail.html", {"product": product})

# --- Funções do Carrinho ---

@require_POST
def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    product = get_object_or_404(Product, pk=product_id)
    
    # Pega a quantidade do POST, default é 1
    quantity = int(request.POST.get('quantity', 1))
    
    pid = str(product.id)
    if pid in cart:
        # Se o produto já está no carrinho, apenas incrementa a quantidade
        cart[pid]['quantity'] += quantity
    else:
        # Adiciona o produto ao carrinho
        cart[pid] = {'quantity': quantity, 'price': str(product.price)}
        
    request.session['cart'] = cart
    return redirect('cart_detail')

def cart_detail(request):
    cart = request.session.get('cart', {})
    detailed_cart = []
    total_price = Decimal('0.00')

    for product_id, item in cart.items():
        product = get_object_or_404(Product, pk=int(product_id))
        subtotal = item['quantity'] * Decimal(item['price'])
        detailed_cart.append({
            'product': product,
            'quantity': item['quantity'],
            'subtotal': subtotal
        })
        total_price += subtotal

    return render(request, 'store/cart.html', {
        'detailed_cart': detailed_cart,
        'total_price': total_price
    })

@require_POST
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    pid = str(product_id)

    if pid in cart:
        del cart[pid]
        request.session['cart'] = cart

    return redirect('cart_detail')
