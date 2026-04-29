import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'electro_parts_store.settings')
django.setup()

from django.contrib.auth.models import User, Group
from products.models import Category, Product, Supplier, Manufacturer, Unit
from django.db import transaction

def run():
    with transaction.atomic():
        Product.objects.all().delete()

        g_manager, _ = Group.objects.get_or_create(name='Менеджеры')
        g_client, _ = Group.objects.get_or_create(name='Клиенты')
        users_to_create = [
            ('admin_user', 'admin@test.com', True, None),
            ('manager_user', 'manager@test.com', False, g_manager),
            ('client_user', 'client@test.com', False, g_client),
        ]

        for username, email, is_super, group in users_to_create:
            user = User.objects.filter(username=username).first()
            if not user:
                if is_super:
                    user = User.objects.create_superuser(username, email, 'pass1234')
                else:
                    user = User.objects.create_user(username, email, 'pass1234')
                print(f"Создан пользователь: {username}")
            
            if group:
                user.groups.add(group)

        cat_tech, _ = Category.objects.get_or_create(name='Техническая литература')
        cat_fic, _ = Category.objects.get_or_create(name='Художественная литература')
        
        sup_main, _ = Supplier.objects.get_or_create(name='Главснаб Книги')
        man_piter, _ = Manufacturer.objects.get_or_create(name='Издательство Питер')
        unit_pc, _ = Unit.objects.get_or_create(name='шт.')

        books = [
            {
                'name': 'Изучаем Python',
                'category': cat_tech,
                'supplier': sup_main,
                'manufacturer': man_piter,
                'unit': unit_pc,
                'price': 2500,
                'quantity': 10,
                'discount': 10,
                'description': 'Лучший учебник для новичков.'
            },
            {
                'name': 'Чистый код',
                'category': cat_tech,
                'supplier': sup_main,
                'manufacturer': man_piter,
                'unit': unit_pc,
                'price': 1800,
                'quantity': 5,
                'discount': 0,
                'description': 'Классика программирования.'
            },
            {
                'name': 'Ведьмак: Последнее желание',
                'category': cat_fic,
                'supplier': sup_main,
                'manufacturer': man_piter,
                'unit': unit_pc,
                'price': 950,
                'quantity': 0,
                'discount': 15,
                'description': 'Первая книга о Геральте.'
            }
        ]

        for book_data in books:
            Product.objects.create(**book_data)

if __name__ == '__main__':
    run()
