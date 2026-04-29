from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Order
from products.models import Product

@login_required
def order_list(request):
    is_staff = request.user.is_superuser or request.user.groups.filter(name='Менеджеры').exists()
    if is_staff:
        orders = Order.objects.all().order_by('-created_at')
    else:
        orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'orders/order_list.html', {'orders': orders})

@login_required
def create_order(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    order = Order.objects.create(user=request.user)
    order.items.add(product)
    return redirect('orders:order_list')

@login_required
def update_status(request, order_id):
    if not (request.user.is_superuser or request.user.groups.filter(name='Менеджеры').exists()):
        return redirect('orders:order_list')
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        order.status = request.POST.get('status')
        order.save()
    return redirect('orders:order_list')
