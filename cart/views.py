from msilib.schema import ListView

from django.shortcuts import render,get_object_or_404
from django.views.decorators.http import require_POST
from myshop.models import Product
from .cart import Cart
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger


@login_required
@require_POST
def add_to_cart(request,product_id):
    try:
        cart = Cart(request)
        product = get_object_or_404(Product, id=product_id)
        cart.add(product)
        context={
            'item_count':len(cart),
            'total_price':cart.get_total_price(),
        }
        return JsonResponse(context)
    except:
        return JsonResponse({'error':'Something went wrong'})

def cart_detail(request):
    cart = Cart(request)
    cart_items = list(cart)
    paginator = Paginator(cart_items, 4)
    page = request.GET.get('page')
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)
    context = {
        'cart_items':cart_items,
        'cart':cart,
        'products':products,
    }
    return render(request,'cart/detail.html',context)
@require_POST
def update_quantity(request):
    item_id = request.POST.get('item_id')
    action = request.POST.get('action')
    try:
        product = get_object_or_404(Product, id=item_id)
        cart = Cart(request)
        if action == 'add':
            cart.add(product)
        elif action == 'decrease':
            cart.decrease(product)
        context = {
            'item_count':len(cart),
            'total_price':cart.get_total_price(),
            'success': True,
            'quantity':cart.cart[item_id]['quantity'],
            'total':cart.cart[item_id]['quantity'] * cart.cart[item_id]['price'],
            'post_price': cart.get_post_price(),
            'finale_price': cart.get_finale_price(),
        }
        return JsonResponse(context)
    except:
        return JsonResponse({'success':False,'error':'Something went wrong'})
@require_POST
def remove_item(request):
    item_id = request.POST.get('item_id')
    try:
        product = get_object_or_404(Product, id=item_id)
        cart = Cart(request)
        cart.remove(product)
        context = {
            'item_count':len(cart),
            'total_price':cart.get_total_price(),
            'finale_price':cart.get_finale_price(),
            'success': True,
        }
        return JsonResponse(context)
    except:
        return JsonResponse({'success':False,'error':'Something went wrong'})
