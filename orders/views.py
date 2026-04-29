from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order
from products.models import Product
from accounts.utils import get_user_role

@login_required
def order_list(request):
    role = get_user_role(request.user)
    if role in ('admin', 'manager'):
        orders = Order.objects.all().order_by('-created_at')
    else:
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/order_list.html', {'orders': orders})

@login_required
def create_order(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    order = Order.objects.create(user=request.user)
    order.items.add(product)
    messages.success(request, f'Заказ №{order.id} успешно создан.')
    return redirect('orders:order_list')

@login_required
def update_status(request, order_id):
    if get_user_role(request.user) not in ('admin', 'manager'):
        messages.error(request, 'Доступ запрещён.')
        return redirect('orders:order_list')
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        order.status = request.POST.get('status')
        order.save()
        messages.success(request, f'Статус заказа №{order.id} обновлён.')
    return redirect('orders:order_list')

@login_required
def delete_order(request, order_id):
    if get_user_role(request.user) not in ('admin', 'manager'):
        messages.error(request, 'Доступ запрещён.')
        return redirect('orders:order_list')
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        order_id_display = order.id
        order.delete()
        messages.success(request, f'Заказ №{order_id_display} удалён.')
        return redirect('orders:order_list')
    return render(request, 'orders/order_confirm_delete.html', {'order': order})
