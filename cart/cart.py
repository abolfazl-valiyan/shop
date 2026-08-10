from itertools import product
from orders.models import Order, OrderItem
from myshop.models import Product
class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('cart')
        if cart is None:
            cart = self.session['cart'] = {}
        self.cart = cart

    def add(self, product):
        product_id = str(product.id)
        if product_id  not in self.cart:
            self.cart[product_id] = {'quantity': 1,'price': product.new_price,'weight': product.weight}
        else:
            if self.cart[product_id]['quantity'] < product.inventory:
                self.cart[product_id]['quantity'] += 1
        self.save()
    def decrease(self, product):
        product_id = str(product.id)
        if self.cart[product_id]['quantity']>1:
            self.cart[product_id]['quantity'] -= 1
        self.save()
    def remove(self, product):
        product_id = str(product.id)
        if product_id in self.cart:
            del self.cart[product_id]
        self.save()
    def clear(self):
        if 'cart' in self.session:
            del self.session['cart']
        self.session.modified = True
    def get_post_price(self):
        weight= sum(item['weight'] * item['quantity'] for item in self.cart.values())
        return weight
    def get_total_price(self):
        price = sum(item['price'] * item['quantity'] for item in self.cart.values())
        return price
    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())
    def __iter__(self):
        product_ids = self.cart.keys()
        products = Product.objects.filter(id__in=product_ids)

        # ساخت یک دیکشنری مجزا برای جلوگیری از ذخیره آبجکت Model در self.cart
        cart_copy = {}
        for product_id, item in self.cart.items():
            cart_copy[product_id] = item.copy()

        # اختصاص آبجکت محصول به کپی موقت
        for product in products:
            product_id = str(product.id)
            if product_id in cart_copy:
                cart_copy[product_id]['product'] = product

        # محاسبه قیمت کل و yield کردن آیتم‌ها
        for item in cart_copy.values():
            item['total'] = item['price'] * item['quantity']
            yield item
    def get_finale_price(self):
        total_price = self.get_total_price() + self.get_post_price()
        return total_price
    def save(self):
        self.session.modified = True

    def save_to_user(self, user):
        if user.is_authenticated or not self.cart:
            return

        if self.session.get('cart_merged', False):
            return

        order, created = Order.objects.get_or_create(buyer=user, paid=False)

        for product_id, item in self.cart.items():
            existing = OrderItem.objects.filter(
                order=order, product_id=int(product_id)
            ).first()
            if existing:
                existing.quantity += item['quantity']
                existing.price = item['price']
                existing.save()
            else:
                OrderItem.objects.create(
                    order=order,
                    product_id=int(product_id),
                    price=item['price'],
                    quantity=item['quantity'],
                )

        self.clear()
        self.session['cart_merged'] = True
        self.session.modified = True