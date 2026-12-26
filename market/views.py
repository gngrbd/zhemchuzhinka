from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from .models import Item, ExchangeRequest
from .forms import ItemForm, RegisterForm, LoginForm, ExchangeRequestForm
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Item, ExchangeRequest, Category
from .forms import ItemForm, RegisterForm, LoginForm, ExchangeRequestForm
from django.db import transaction


def home(request):
    """
    Главная страница — отображает доступные вещи с фильтрами и пагинацией.
    """
    items = Item.objects.filter(status='available').select_related('category')
    categories = Category.objects.all().order_by('name')

    query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    allow_money = request.GET.get('allow_money') == 'on'

    if query:
        items = items.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )

    if category_id:
        try:
            items = items.filter(category_id=int(category_id))
        except ValueError:
            category_id = ''

    if allow_money:
        items = items.filter(allow_money=True)

    paginator = Paginator(items, 8)
    page_obj = paginator.get_page(request.GET.get('page'))

    # Сохраняем активные фильтры, чтобы переход на другую страницу их не сбрасывал
    filter_params = request.GET.copy()
    filter_params.pop('page', None)
    filter_query = filter_params.urlencode()

    return render(request, 'market/home.html', {
        'items': page_obj,
        'page_obj': page_obj,
        'categories': categories,
        'query': query,
        'selected_category': category_id,
        'allow_money': allow_money,
        'filter_query': filter_query,
    })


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
    Выход из системы (только через POST для защиты от CSRF).
    """
    if request.method == 'POST':
        logout(request)
        messages.info(request, 'Вы вышли из аккаунта.')
    return redirect('market:home')


@login_required
def create_exchange_request(request, wanted_item_id):
    """
    Создание заявки на обмен.
    """
    wanted_item = get_object_or_404(Item, id=wanted_item_id)

    if wanted_item.owner == request.user:
        return redirect('market:item_detail', item_id=wanted_item_id)

    if wanted_item.status != 'available':
        return redirect('market:item_detail', item_id=wanted_item_id)

    user_items = Item.objects.filter(owner=request.user, status='available')
    has_items = user_items.exists()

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
        'has_items': has_items,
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
    if request.method != 'POST' or action not in ('accept', 'reject'):
        return redirect('market:profile')

    with transaction.atomic():
        exchange_req = get_object_or_404(
            ExchangeRequest.objects.select_for_update(of=('self',)),
            id=request_id,
            wanted_item__owner=request.user,
        )

        if exchange_req.status != 'pending':
            messages.warning(request, 'По этой заявке уже принято решение.')
            return redirect('market:profile')

        if action == 'accept':
            # Блокируем обе вещи в отсортированном по id порядке, чтобы снизить риск deadlock
            item_ids = sorted([exchange_req.offered_item_id, exchange_req.wanted_item_id])
            locked_items = {
                item.id: item
                for item in Item.objects.select_for_update().filter(id__in=item_ids).order_by('id')
            }
            offered_item = locked_items[exchange_req.offered_item_id]
            wanted_item = locked_items[exchange_req.wanted_item_id]

            if offered_item.status != 'available' or wanted_item.status != 'available':
                exchange_req.status = 'rejected'
                exchange_req.save(update_fields=['status'])
                messages.warning(request, 'Одна из вещей уже участвует в другом обмене — заявка отклонена.')
                return redirect('market:profile')

            exchange_req.status = 'accepted'
            exchange_req.save(update_fields=['status'])

            offered_item.status = 'exchanged'
            offered_item.save(update_fields=['status'])

            wanted_item.status = 'exchanged'
            wanted_item.save(update_fields=['status'])

            # Авто-отклонение всех остальных pending-заявок на обе вещи
            ExchangeRequest.objects.filter(
                status='pending'
            ).filter(
                Q(offered_item_id__in=item_ids) | Q(wanted_item_id__in=item_ids)
            ).exclude(
                id=exchange_req.id
            ).update(status='rejected')

            messages.success(request, 'Обмен принят! Вещи отмечены как обменянные, конкурирующие заявки отклонены.')

        elif action == 'reject':
            exchange_req.status = 'rejected'
            exchange_req.save(update_fields=['status'])
            messages.info(request, 'Заявка на обмен отклонена.')

    return redirect('market:profile')

@login_required
def cancel_exchange_request(request, request_id):
    """
    Отмена своей отправленной заявки на обмен (только pending и только POST).
    """
    exchange_req = get_object_or_404(
        ExchangeRequest,
        id=request_id,
        from_user=request.user,
    )

    if request.method == 'POST':
        if exchange_req.status == 'pending':
            exchange_req.delete()
            messages.success(request, 'Заявка на обмен отменена.')
        else:
            messages.warning(request, 'Нельзя отменить заявку, по которой уже принято решение.')

    return redirect('market:profile')