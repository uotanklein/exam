from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
import os
from .models import Product, Supplier
from .forms import ProductForm

def get_user_role(user):
    """Исправленное получение роли пользователя (Задача №2 из README)"""
    if not user.is_authenticated:
        return 'guest'
    if user.is_superuser:
        return 'admin'
    if user.groups.filter(name='Менеджеры').exists():
        return 'manager'
    if user.groups.filter(name='Клиенты').exists():
        return 'client'
    return 'guest'

def product_list(request):
    """Список книг с поиском, фильтрацией и сортировкой"""
    user_role = get_user_role(request.user)
    
    is_staff = user_role in ['admin', 'manager']

    products = Product.objects.select_related('category', 'manufacturer', 'supplier', 'unit')

    if is_staff:
        search_query = request.GET.get('search', '')
        if search_query:
            products = products.filter(
                Q(name__icontains=search_query) |
                Q(description__icontains=search_query)
            )

        supplier_filter = request.GET.get('supplier', '')
        if supplier_filter:
            products = products.filter(supplier_id=supplier_filter)

        sort_by = request.GET.get('sort', 'name')
        sort_mapping = {
            'quantity_asc': 'quantity',
            'quantity_desc': '-quantity',
            'name': 'name'
        }
        products = products.order_by(sort_mapping.get(sort_by, 'name'))
        
        suppliers = Supplier.objects.all()
    else:
        suppliers = None
        search_query = ''
        supplier_filter = ''
        sort_by = 'name'
        products = products.order_by('name')

    paginator = Paginator(products, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'products/product_list.html', {
        'page_obj': page_obj,
        'user_role': user_role,
        'suppliers': suppliers,
        'search_query': search_query,
        'supplier_filter': supplier_filter,
        'sort_by': sort_by,
    })

@login_required
def product_create(request):
    """Создание книги доступно админу и менеджеру"""
    if get_user_role(request.user) not in ['admin', 'manager']:
        messages.error(request, 'Доступ запрещен.')
        return redirect('products:product_list')

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Книга добавлена.')
            return redirect('products:product_list')
    else:
        form = ProductForm()
    return render(request, 'products/product_form.html', {'form': form, 'title': 'Добавить книгу'})

@login_required
def product_update(request, pk):
    """Обновление книги с очисткой старых файлов (Реализовано TODO)"""
    if get_user_role(request.user) not in ['admin', 'manager']:
        messages.error(request, 'Доступ запрещен.')
        return redirect('products:product_list')

    product = get_object_or_404(Product, pk=pk)

    if request.method == 'POST':
        old_image_path = product.image.path if product.image else None
        
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            if 'image' in request.FILES and old_image_path:
                if os.path.exists(old_image_path):
                    os.remove(old_image_path)
            
            form.save()
            messages.success(request, 'Книга обновлена.')
            return redirect('products:product_list')
    else:
        form = ProductForm(instance=product)
    return render(request, 'products/product_form.html', {'form': form, 'product': product})

@login_required
def product_delete(request, pk):
    """Удаление книги"""
    if get_user_role(request.user) not in ['admin', 'manager']:
        messages.error(request, 'Доступ запрещен.')
        return redirect('products:product_list')

    product = get_object_or_404(Product, pk=pk)
    if request.method == 'POST':
        if product.image:
            product.image.delete()
        product.delete()
        messages.success(request, 'Книга удалена.')
        return redirect('products:product_list')
    return render(request, 'products/product_confirm_delete.html', {'product': product})
