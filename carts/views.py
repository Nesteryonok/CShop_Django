from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from goods.models import Products
from carts.models import Cart

@login_required
def cart_add(request, product_id):
    product = get_object_or_404(Products, id=product_id)
    
    cart, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
    )
    
    if not created:
        cart.quantity += 1
        cart.save()
        messages.success(request, 'Количество товара увеличено')
    else:
        cart.quantity = 1
        cart.save()
        messages.success(request, 'Товар добавлен в корзину')
    
    return redirect(request.META.get('HTTP_REFERER', 'catalog:index'))

@login_required
def cart_change(request, product_id):
    cart = get_object_or_404(Cart, user=request.user, product_id=product_id)
    
    if cart.quantity > 1:
        cart.quantity -= 1
        cart.save()
        messages.success(request, 'Количество товара уменьшено')
    else:
        cart.delete()
        messages.success(request, 'Товар удалён из корзины')
    
    return redirect('user:users_cart')

@login_required
def cart_remove(request, product_id):
    cart = get_object_or_404(Cart, user=request.user, product_id=product_id)
    cart.delete()
    messages.success(request, 'Товар удалён из корзины')
    
    return redirect('user:users_cart')