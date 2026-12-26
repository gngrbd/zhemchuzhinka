from django.urls import path
from . import views

app_name = 'market'  # Это нужно для именования URL-ов

urlpatterns = [
    # Главная страница - список всех вещей
    path('', views.home, name='home'),

    path('item/<int:item_id>/', views.item_detail, name='item_detail'),

    path('add/', views.add_item, name='add_item'),

    path('profile/', views.profile, name='profile'),

    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

    path('item/<int:wanted_item_id>/exchange/', views.create_exchange_request, name='create_exchange_request'),
    path('exchange/<int:request_id>/cancel/', views.cancel_exchange_request, name='cancel_exchange_request'),
    path('exchange/<int:request_id>/<str:action>/', views.respond_exchange_request, name='respond_exchange_request'),

    path('about/', views.about, name='about'),

    # Редактирование и удаление вещи
    path('item/<int:item_id>/edit/', views.edit_item, name='edit_item'),
    path('item/<int:item_id>/delete/', views.delete_item, name='delete_item'),
]