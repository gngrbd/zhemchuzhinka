from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),  # Админка (уже была)
    path('', include('market.urls')),  # Главная страница нашего приложения
    
]