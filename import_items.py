import os
import django
import csv

# Настройка Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from market.models import Category, Tag, Item
from django.contrib.auth.models import User

def import_items_from_csv(csv_file):
    """Импортирует вещи из CSV файла"""
    
    # Получаем или создаём админа
    admin_user, created = User.objects.get_or_create(username='gngbrd')
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
        print(f"Пользователь 'gngbrd' создан")
    
    with open(csv_file, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        
        for row in reader:
            # Получаем или создаём категорию
            category, _ = Category.objects.get_or_create(
                name=row['category_name'],
                defaults={'description': f'Категория {row["category_name"]}'}
            )
            
            # Создаём вещь
            item = Item.objects.create(
                title=row['title'],
                description=row['description'],
                category=category,
                owner=admin_user,
                status=row['status'],
            )
            
            # Добавляем теги (они разделены точкой с запятой)
            if row['tags']:
                tag_names = row['tags'].split(';')
                for tag_name in tag_names:
                    tag_name = tag_name.strip()
                    if tag_name:
                        tag, _ = Tag.objects.get_or_create(name=tag_name)
                        item.tags.add(tag)
            
            item.save()
            print(f"✅ Добавлено: {item.title}")
    
    print(f"\n🎉 Готово! Импортировано {Item.objects.count()} вещей")
    print(f"📊 Категорий: {Category.objects.count()}")
    print(f"🏷️ Тегов: {Tag.objects.count()}")

if __name__ == '__main__':
    csv_path = os.path.join(os.path.dirname(__file__), 'items.csv')
    import_items_from_csv(csv_path)