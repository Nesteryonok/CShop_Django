from django.http import HttpResponse
from django.shortcuts import render

from goods.models import Categories, Products

def index(request):

    categories = Categories.objects.all()
    products = Products.objects.all() 
    context = {
        'title': 'Главная',
        'content': "Магазин",
        'products': products,  
    }

    return render(request, 'main/index.html', context)

