from django.contrib.auth.decorators import login_required
from django.contrib import auth, messages
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.db import transaction
import json
from carts.models import Cart
from users.forms import ProfileForm, UserLoginForm, UserRegistrationForm


def login(request):
    if request.method == 'POST':
        form = UserLoginForm(data=request.POST)
        if form.is_valid():
            username = request.POST['username']
            password = request.POST['password']
            user = auth.authenticate(username=username, password=password)
            if user:
                auth.login(request, user)
                messages.success(request, f"{username}, Вы вошли в аккаунт!!!")
                
                if request.POST.get('next', None):
                    return HttpResponseRedirect(request.POST.get('next'))
                
                return HttpResponseRedirect(reverse('main:index'))
    else:
        form = UserLoginForm()
         
    context = {
        "title": "Авторизация",
        "form": form
    }
    return render(request, "users/login.html", context)


def registration(request):
    if request.method == 'POST':
        form = UserRegistrationForm(data=request.POST)
        if form.is_valid():
            form.save()
            user = form.instance
            auth.login(request, user)
            messages.success(request, f"{user.username}, Вы зарегистрированы !!!")
            return HttpResponseRedirect(reverse('main:index'))
    else:
        form = UserRegistrationForm()

    context = {
        "title": "Регистрация",
        'form': form
    }
    return render(request, "users/registration.html", context)


@login_required
def profile(request):
    if request.method == 'POST':
        form = ProfileForm(data=request.POST, instance=request.user, files=request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль успешно обновлен!!!")
            return HttpResponseRedirect(reverse('user:profile'))
    else:
        form = ProfileForm(instance=request.user)

    context = {
        "title": "Кабинет",
        'form': form
    }
    return render(request, "users/profile.html", context)


@login_required
def users_cart(request):
    carts = Cart.objects.filter(user=request.user)
    total_price = sum(cart.products_price() for cart in carts)
    
    context = {
        'carts': carts,
        'total_price': total_price,
    }
    return render(request, 'users/users_cart.html', context)


@login_required
def logout(request):
    messages.success(request, f"{request.user.username}, Вы вышли из аккаунта!!!")
    auth.logout(request)
    return redirect(reverse('main:index'))


@csrf_exempt
@login_required
def create_order(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            
            first_name = data.get('firstName')
            last_name = data.get('lastName')
            email = data.get('email')
            address = data.get('address')
            
            # Валидация данных
            if not all([first_name, last_name, email, address]):
                return JsonResponse({
                    'status': 'error',
                    'message': 'Пожалуйста, заполните все поля'
                }, status=400)
            
            # Здесь можно сохранить заказ в базу данных
            # Например, создать модель Order и сохранить данные
            # Но для простоты пока просто выводим сообщение
            
            # Очищаем корзину пользователя
            Cart.objects.filter(user=request.user).delete()
            
            return JsonResponse({
                'status': 'success',
                'message': f'Заказ успешно оформлен!\nИмя: {first_name} {last_name}\nEmail: {email}\nАдрес: {address}'
            })
            
        except json.JSONDecodeError:
            return JsonResponse({
                'status': 'error',
                'message': 'Неверный формат данных'
            }, status=400)
        except Exception as e:
            return JsonResponse({
                'status': 'error',
                'message': f'Произошла ошибка: {str(e)}'
            }, status=500)
    
    return JsonResponse({
        'status': 'error',
        'message': 'Неверный метод запроса'
    }, status=405)