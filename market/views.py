from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .models import Item, ExchangeRequest
from .forms import ItemForm, RegisterForm, LoginForm, ExchangeRequestForm


def home(request):
    """
    Главная страница — отображает список всех доступных для обмена вещей.
    """
    items = Item.objects.filter(status='available')
    return render(request, 'market/home.html', {'items': items})


def item_detail(request, item_id):
    """
    Страница с подробной информацией о вещи.
    """
    item = get_object_or_404(Item, pk=item_id)
    tags = item.tags.all()
    return render(request, 'market/item_detail.html', {
        'item': item,
        'tags': tags,
    })


@login_required
def add_item(request):
    """
    Страница и логика добавления новой вещи.
    """
    if request.method == 'POST':
        form = ItemForm(request.POST)
        if form.is_valid():
            new_item = form.save(commit=False)
            new_item.owner = request.user
            new_item.save()
            form.save_m2m()
            return redirect('market:home')
    else:
        form = ItemForm()

    return render(request, 'market/add_item.html', {'form': form})


@login_required
def profile(request):
    """
    Личный кабинет пользователя: его вещи и заявки на обмен.
    """
    user = request.user
    user_items = Item.objects.filter(owner=user)
    sent_requests = ExchangeRequest.objects.filter(from_user=user)
    received_requests = ExchangeRequest.objects.filter(wanted_item__owner=user)

    return render(request, 'market/profile.html', {
        'user': user,
        'user_items': user_items,
        'sent_requests': sent_requests,
        'received_requests': received_requests,
    })


def register(request):
    """
    Страница регистрации нового пользователя.
    """
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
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
    Создание заявки на обмен.
    """
    wanted_item = get_object_or_404(Item, id=wanted_item_id)

    if wanted_item.owner == request.user:
        return redirect('market:item_detail', item_id=wanted_item_id)

    user_items = Item.objects.filter(owner=request.user, status='available')

    if request.method == 'POST':
        form = ExchangeRequestForm(request.POST)
        form.fields['offered_item'].queryset = user_items

        if form.is_valid():
            exchange_req = form.save(commit=False)
            exchange_req.wanted_item = wanted_item
            exchange_req.from_user = request.user
            exchange_req.status = 'pending'
            exchange_req.save()
            return redirect('market:profile')
    else:
        form = ExchangeRequestForm()
        form.fields['offered_item'].queryset = user_items

    return render(request, 'market/exchange_request.html', {
        'form': form,
        'wanted_item': wanted_item,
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

@login_required
def respond_exchange_request(request, request_id, action):
    """
    Принятие или отклонение входящей заявки на обмен владельцем вещи.
    """
    exchange_req = get_object_or_404(
        ExchangeRequest,
        id=request_id,
        wanted_item__owner=request.user
    )

    if request.method == 'POST' and exchange_req.status == 'pending':
        if action == 'accept':
            exchange_req.status = 'accepted'
            exchange_req.save()

            exchange_req.offered_item.status = 'exchanged'
            exchange_req.offered_item.save()

            exchange_req.wanted_item.status = 'exchanged'
            exchange_req.wanted_item.save()
        elif action == 'reject':
            exchange_req.status = 'rejected'
            exchange_req.save()

    return redirect('market:profile')