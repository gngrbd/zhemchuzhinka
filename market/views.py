from .models import Item, ExchangeRequest
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required # Для будущего требования "Авторизация"
from .forms import ItemForm

from django.contrib.auth import login, logout
from .forms import RegisterForm, LoginForm

from django.shortcuts import render, redirect, get_object_or_404

from .forms import ItemForm, ExchangeRequestForm


def home(request):
    """
    Главная страница - отображает список всех доступных для обмена вещей.
    """
    # Получаем все вещи со статусом "available" из базы данных
    items = Item.objects.filter(status='available')
    
    # Передаём данные в шаблон
    context = {
        'items': items,
    }
    
    # Возвращаем отрендеренный шаблон
    return render(request, 'market/home.html', context)

def item_detail(request, item_id):
    """
    Страница с подробной информацией о вещи.
    """
    # Получаем вещь по ID или возвращаем ошибку 404
    item = Item.objects.get(pk=item_id)
    
    # Получаем все теги вещи
    tags = item.tags.all()
    
    # Контекст для шаблона
    context = {
        'item': item,
        'tags': tags,
    }
    
    return render(request, 'market/item_detail.html', context)


@login_required # Пока разрешим всем, но эта декорация пригодится для доп. баллов позже
def add_item(request):
    """
    Страница и логика добавления новой вещи.
    """
    if request.method == 'POST':
        # Если данные пришли из формы, создаем экземпляр формы с этими данными
        form = ItemForm(request.POST)
        if form.is_valid():
            # Сохраняем форму, но пока не записываем в БД (commit=False)
            new_item = form.save(commit=False)
            # Назначаем текущего пользователя владельцем (пока берем первого попавшегося для теста)
            from django.contrib.auth.models import User
            new_item.owner = request.user
            new_item.save() # Теперь сохраняем в БД
            
            # Сохраняем теги (для ManyToMany полей это делается после save())
            form.save_m2m()
            
            # Перенаправляем пользователя на главную страницу после успеха
            return redirect('market:home')
    else:
        # Если это обычный GET-запрос, показываем пустую форму
        form = ItemForm()
    
    return render(request, 'market/add_item.html', {'form': form})

@login_required
def profile(request):
    """
    Личный кабинет пользователя.
    Показывает вещи пользователя и его заявки на обмен.
    """
    # Получаем текущего пользователя
    user = request.user
    
    # Получаем все вещи этого пользователя
    user_items = Item.objects.filter(owner=user)
    
    # Получаем заявки, где пользователь предлагает свою вещь
    sent_requests = ExchangeRequest.objects.filter(from_user=user)
    
    # Получаем заявки, где кто-то предлагает обмен с вещью пользователя
    received_requests = ExchangeRequest.objects.filter(wanted_item__owner=user)
    
    # Контекст для шаблона
    context = {
        'user': user,
        'user_items': user_items,
        'sent_requests': sent_requests,
        'received_requests': received_requests,
    }
    
    return render(request, 'market/profile.html', context)


def register(request):
    """
    Страница регистрации нового пользователя.
    """
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Автоматически входим после регистрации
            return redirect('market:home')
    else:
        form = RegisterForm()
    
    return render(request, 'market/register.html', {'form': form})


def user_login(request):
    """
    Страница входа для существующего пользователя.
    """
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('market:home')
    else:
        form = LoginForm()
    
    return render(request, 'market/login.html', {'form': form})


def user_logout(request):
    """
    Выход из системы.
    """
    logout(request)
    return redirect('market:home')

@login_required
def create_exchange_request(request, wanted_item_id):
    """
    Страница создания заявки на обмен.
    wanted_item_id - это ID вещи, которую пользователь ХОЧЕТ получить.
    """
    # Получаем вещь, которую хотят получить, или выдаем ошибку 404
    wanted_item = get_object_or_404(Item, id=wanted_item_id)
    
    # Защита: нельзя предложить обмен на свою же собственную вещь
    if wanted_item.owner == request.user:
        return redirect('market:item_detail', item_id=wanted_item_id)
    
    # Показываем в выпадающем списке ТОЛЬКО вещи текущего пользователя, которые доступны
    user_items = Item.objects.filter(owner=request.user, status='available')
    
    if request.method == 'POST':
        form = ExchangeRequestForm(request.POST)
        # Ограничиваем выбор в поле offered_item только вещами пользователя
        form.fields['offered_item'].queryset = user_items
        
        if form.is_valid():
            # Сохраняем, но пока не вносим в БД
            exchange_req = form.save(commit=False)
            # Заполняем скрытые поля автоматически
            exchange_req.wanted_item = wanted_item
            exchange_req.from_user = request.user
            exchange_req.status = 'pending'
            exchange_req.save() # Теперь сохраняем в БД
            
            # Перенаправляем в личный кабинет, чтобы пользователь увидел свою заявку
            return redirect('market:profile')
    else:
        form = ExchangeRequestForm()
        form.fields['offered_item'].queryset = user_items
    
    return render(request, 'market/exchange_request.html', {
        'form': form, 
        'wanted_item': wanted_item
    })


def about(request):
    """
    Страница 'О нас' — рассказывает о проекте Жемчужинка.
    """
    return render(request, 'market/about.html')

@login_required
def edit_item(request, item_id):
    """
    Редактирование своей вещи.
    """
    item = get_object_or_404(Item, id=item_id, owner=request.user)
    
    if request.method == 'POST':
        form = ItemForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            return redirect('market:profile')
    else:
        form = ItemForm(instance=item)
    
    return render(request, 'market/edit_item.html', {'form': form, 'item': item})


@login_required
def delete_item(request, item_id):
    """
    Удаление своей вещи.
    """
    item = get_object_or_404(Item, id=item_id, owner=request.user)
    
    if request.method == 'POST':
        item.delete()
        return redirect('market:profile')
    
    return render(request, 'market/delete_item.html', {'item': item})