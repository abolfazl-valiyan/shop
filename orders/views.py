from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import *
from account.models import ShopUser
import random
from django.contrib.auth import login
from .models import OrderItem, Order
from cart.cart import Cart
from django.contrib.auth.decorators import login_required
from cart.common.KaveSms import send_sms_with_template
from django.conf import settings
from django.http import JsonResponse
from django.contrib.auth import logout

import requests
import json


# Create your views here.
def verify_phone(request):
    if request.user.is_authenticated:
        return redirect('orders:create-order')
    if request.method == "POST":
        form = PhoneValidationForm(request.POST)
        if form.is_valid():
            phone = form.cleaned_data['phone']
            if ShopUser.objects.filter(phone=phone).exists():
                messages.info(request, 'کد ورود برای شما ارسال شد.')
                tokens = {'token': ''.join(random.choices('0123456789', k=6))}
                request.session['verification_code'] = tokens['token']
                request.session['phone'] = phone
                print(tokens)
                # send_sms_with_template(phone,tokens,'verify')
                return redirect('orders:verify-code')

            else:
                tokens = {'token': ''.join(random.choices('0123456789', k=6))}
                request.session['verification_code'] = tokens['token']
                request.session['phone'] = phone
                print(tokens)
                # send_sms_with_template(phone,tokens,'verify')
                messages.success(request, 'message successfully sent')
                return redirect('orders:verify-code')
    else:
        form = PhoneValidationForm()
    return render(request, 'verify_phone.html', {'form': form})


def verify_code(request):
    if request.method == "POST":
        code = request.POST.get('code')
        if code:
            verification_code = request.session['verification_code']
            phone = request.session.get('phone')
            if code == verification_code:
                user, created = ShopUser.objects.get_or_create(phone=phone)
                if created:
                    user.set_password('123456')
                    user.save()
                    print(user)
                    cart = Cart(request)
                    cart.save_to_user(user)

                    # send sms
                login(request, user ,backend='django.contrib.auth.backends.ModelBackend')
                request.session.pop('verification_code', None)
                request.session.pop('phone', None)
                if 'verification_code' in request.session:
                    del request.session['verification_code']
                if 'phone' in request.session:
                    del request.session['phone']

                return redirect('orders:create-order')
            else:
                messages.error(request, 'Verification code does not match')
    return render(request, 'verify-code.html', )


def logout_view(request):
    cart = request.session.get('cart')
    logout(request)
    request.session['cart'] = cart
    return redirect('shop:products')
@login_required
def create_order(request):
    cart = Cart(request)
    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            order = form.save()
            order.buyer = request.user
            order.save()
            for item in cart:
                OrderItem.objects.create(order=order, product=item['product'], price=item['price'],
                                         quantity=item['quantity'])
                cart.clear()
                request.session['order_id'] = order.id
            return redirect('orders:send_request')
    else:
        form = OrderCreateForm()
    return render(request, 'create-order.html', {'form': form, 'cart': cart})


# ? sandbox merchant
if settings.SANDBOX:
    sandbox = 'sandbox'
else:
    sandbox = 'www'

ZP_API_REQUEST = f"https://{sandbox}.zarinpal.com/pg/rest/WebGate/PaymentRequest.json"
ZP_API_VERIFY = f"https://{sandbox}.zarinpal.com/pg/rest/WebGate/PaymentVerification.json"
ZP_API_STARTPAY = f"https://{sandbox}.zarinpal.com/pg/StartPay/"

# Important: need to edit for realy server.
CallbackURL = 'http://127.0.0.1:8000/orders/verify/'


def send_request(request):
    order = Order.objects.get(id=request.session['order_id'])
    description = ""
    for item in order.items.all():
        description += str(item.product.name) + ", "

    data = {
        "MerchantID": settings.MERCHANT,
        "Amount": order.get_finale_cost(),
        "Description": description,
        "Phone": request.user.phone,
        "CallbackURL": CallbackURL,
    }

    data = json.dumps(data)
    headers = {
        'accept': 'application/json',
        'content-type': 'application/json',
        'content-length': str(len(data))
    }

    try:
        response = requests.post(ZP_API_REQUEST, data=data, headers=headers, timeout=10)

        if response.status_code == 200:
            response_data = response.json()
            authority = response_data['Authority']
            if response_data['Status'] == 100:
                return redirect(ZP_API_STARTPAY + authority)
            else:
                return JsonResponse({'status': False, 'code': str(response_data['Status'])})
        else:
            return JsonResponse({'status': False, 'code': f"HTTP {response.status_code}"})

    except requests.exceptions.Timeout:
        return JsonResponse({'status': False, 'code': 'timeout'})
    except requests.exceptions.ConnectionError:
        return JsonResponse({'status': False, 'code': 'connection error'})


def verify(request):
    order = Order.objects.get(id=request.session['order_id'])

    data = {
        "MerchantID": settings.MERCHANT,
        "Amount": order.get_finale_cost(),
        "Authority": request.GET.get('Authority'),
    }

    data = json.dumps(data)
    headers = {
        'accept': 'application/json',
        'content-type': 'application/json',
        'content-length': str(len(data))
    }

    try:
        response = requests.post(ZP_API_VERIFY, data=data, headers=headers)
        if response.status_code == 200:
            response_data = response.json()
            if response_data['Status'] == 100:
                for item in order.items.all():
                    item.product.inventory -= item.quantity
                    item.product.save()
                order.paid = True
                order.save()
                context = {
                    'success': True,
                    'RefID':response_data['RefID'],
                    'order_id': order.id
                }
                return render(request,'peyment-tracking.html',context)
            else:
                return render(request,'peyment-tracking.html',{'status':False})
        else:
            return JsonResponse({'status': False, 'code': f"HTTP {response.status_code}"})
        # del request.session['order_id']

    except requests.exceptions.RequestException as e:
        return JsonResponse({'status': False, 'code': 'request error', 'message': str(e)})
def order_list(request):
    user = request.user
    orders = Order.objects.filter(buyer=user)
    return  render(request,'orders-list.html',{'orders': orders})
def order_details(request,id):
    order = Order.objects.get(id=id)
    return render(request,'order-detail.html',{'order': order})