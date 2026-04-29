from django.urls import path
from . import views

app_name = 'orders'

urlpatterns = [
    path('', views.order_list, name='order_list'),
    path('create/<int:product_id>/', views.create_order, name='create_order'),
    path('update/<int:order_id>/', views.update_status, name='update_status'),
    path('delete/<int:order_id>/', views.delete_order, name='delete_order'),
]
