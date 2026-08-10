import json
import requests
import graphene
from graphene_django import DjangoObjectType
from django.shortcuts import get_object_or_404
from django.conf import settings
from graphql_jwt.decorators import login_required

from .models import Order, OrderItem
from cart.cart import Cart


# ==========================================
# 1. GRAPHQL TYPES
# ==========================================
class OrderItemType(DjangoObjectType):
    total_cost = graphene.Int()

    class Meta:
        model = OrderItem
        fields = ('id', 'order', 'product', 'price', 'quantity', 'weight')

    def resolve_total_cost(self, info):
        return self.get_cost()


class OrderType(DjangoObjectType):
    total_cost = graphene.Int()
    post_cost = graphene.Int()
    finale_cost = graphene.Int()

    class Meta:
        model = Order
        fields = (
            'id',
            'buyer',
            'first_name',
            'last_name',
            'phone',
            'address',
            'postal_code',
            'province',
            'city',
            'created',
            'updated',
            'paid',
            'items',
        )

    def resolve_total_cost(self, info):
        return self.get_total_cost()

    def resolve_post_cost(self, info):
        return self.get_post_cost()

    def resolve_finale_cost(self, info):
        return self.get_finale_cost()


# ==========================================
# 2. QUERIES
# ==========================================
class Query(graphene.ObjectType):
    user_orders = graphene.List(
        OrderType,
        description="Retrieve all orders for the currently authenticated user"
    )
    order_detail = graphene.Field(
        OrderType,
        id=graphene.Int(required=True),
        description="Retrieve specific order details by ID for the logged-in user"
    )

    @login_required
    def resolve_user_orders(root, info):
        user = info.context.user
        return Order.objects.filter(buyer=user)

    @login_required
    def resolve_order_detail(root, info, id):
        user = info.context.user
        return get_object_or_404(Order, id=id, buyer=user)


# ==========================================
# 3. MUTATIONS
# ==========================================

# ------------------------------------------
# A. Create Order from Cart
# ------------------------------------------
class CreateOrder(graphene.Mutation):
    class Arguments:
        first_name = graphene.String(required=True)
        last_name = graphene.String(required=True)
        phone = graphene.String(required=True)
        address = graphene.String(required=True)
        postal_code = graphene.String(required=True)
        province = graphene.String(required=True)
        city = graphene.String(required=True)

    order = graphene.Field(OrderType)
    success = graphene.Boolean()

    @login_required
    def mutate(root, info, first_name, last_name, phone, address, postal_code, province, city):
        request = info.context
        cart = Cart(request)

        if len(cart) == 0:
            raise Exception("Your cart is empty.")

        # Create Order
        order = Order.objects.create(
            buyer=request.user,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            address=address,
            postal_code=postal_code,
            province=province,
            city=city
        )

        # Create Order Items from Cart
        for item in cart:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                price=item['price'],
                quantity=item['quantity'],
                weight=item.get('weight', 0)
            )

        # Clear Cart after placing order
        cart.clear()

        return CreateOrder(order=order, success=True)


# ------------------------------------------
# B. Request ZarinPal Payment URL
# ------------------------------------------
class RequestPayment(graphene.Mutation):
    class Arguments:
        order_id = graphene.Int(required=True)

    payment_url = graphene.String()
    status = graphene.Boolean()

    @login_required
    def mutate(root, info, order_id):
        request = info.context
        order = get_object_or_404(Order, id=order_id, buyer=request.user)

        sandbox = 'sandbox' if getattr(settings, 'SANDBOX', True) else 'www'
        zp_api_request = f"https://{sandbox}.zarinpal.com/pg/rest/WebGate/PaymentRequest.json"
        zp_api_startpay = f"https://{sandbox}.zarinpal.com/pg/StartPay/"
        callback_url = getattr(settings, 'ZARINPAL_CALLBACK_URL', 'http://127.0.0.1:8000/orders/verify/')

        description = ", ".join([item.product.name for item in order.items.all()])

        data = {
            "MerchantID": settings.MERCHANT,
            "Amount": order.get_finale_cost(),
            "Description": description,
            "Phone": order.phone,
            "CallbackURL": callback_url,
        }

        headers = {'content-type': 'application/json'}
        response = requests.post(zp_api_request, data=json.dumps(data), headers=headers, timeout=10)

        if response.status_code == 200:
            response_data = response.json()
            if response_data.get('Status') == 100:
                authority = response_data['Authority']
                return RequestPayment(payment_url=f"{zp_api_startpay}{authority}", status=True)

        return RequestPayment(payment_url=None, status=False)


# ------------------------------------------
# Root Mutation
# ------------------------------------------
class Mutation(graphene.ObjectType):
    create_order = CreateOrder.Field()
    request_payment = RequestPayment.Field()