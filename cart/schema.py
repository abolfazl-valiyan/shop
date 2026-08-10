import graphene
from django.shortcuts import get_object_or_404
from myshop.models import Product
from myshop.schema import ProductType  # Import ProductType directly from myshop.schema
from .cart import Cart
from graphql_jwt.decorators import login_required  # 👈 اضافه کردن دکوراتور لاگین

# ==========================================
# 1. GRAPHQL TYPES
# ==========================================
class CartItemType(graphene.ObjectType):
    product = graphene.Field(ProductType)
    quantity = graphene.Int()
    price = graphene.Int()
    weight = graphene.Int()
    total = graphene.Int()


class CartType(graphene.ObjectType):
    items = graphene.List(CartItemType)
    item_count = graphene.Int()
    total_price = graphene.Int()
    post_price = graphene.Int()
    finale_price = graphene.Int()


# ==========================================
# 2. QUERIES
# ==========================================
class Query(graphene.ObjectType):
    cart_detail = graphene.Field(
        CartType,
        description="Retrieve full details of the user's shopping cart"
    )
    @login_required
    def resolve_cart_detail(root, info):
        request = info.context
        cart = Cart(request)

        items_data = []
        for item in cart:
            items_data.append(
                CartItemType(
                    product=item['product'],
                    quantity=item['quantity'],
                    price=item['price'],
                    weight=item['weight'],
                    total=item['total'],
                )
            )

        return CartType(
            items=items_data,
            item_count=len(cart),
            total_price=cart.get_total_price(),
            post_price=cart.get_post_price(),
            finale_price=cart.get_finale_price(),
        )


# ==========================================
# 3. MUTATIONS
# ==========================================

# ------------------------------------------
# A. Add Product to Cart
# ------------------------------------------
class AddToCart(graphene.Mutation):
    class Arguments:
        product_id = graphene.Int(required=True)

    cart = graphene.Field(CartType)
    success = graphene.Boolean()

    @login_required
    def mutate(root, info, product_id):
        request = info.context
        product = get_object_or_404(Product, id=product_id)
        cart = Cart(request)
        cart.add(product)

        return AddToCart(
            cart=Query.resolve_cart_detail(root, info),
            success=True
        )


# ------------------------------------------
# B. Update Cart Item Quantity
# ------------------------------------------
class UpdateCartQuantity(graphene.Mutation):
    class Arguments:
        product_id = graphene.Int(required=True)
        action = graphene.String(required=True, description="Accepts 'add' or 'decrease'")

    cart = graphene.Field(CartType)
    success = graphene.Boolean()

    @login_required
    def mutate(root, info, product_id, action):
        request = info.context
        product = get_object_or_404(Product, id=product_id)
        cart = Cart(request)

        if action == "add":
            cart.add(product)
        elif action == "decrease":
            cart.decrease(product)
        else:
            raise Exception("Invalid action. Allowed values are 'add' or 'decrease'.")

        return UpdateCartQuantity(
            cart=Query.resolve_cart_detail(root, info),
            success=True
        )


# ------------------------------------------
# C. Remove Item from Cart
# ------------------------------------------
class RemoveFromCart(graphene.Mutation):
    class Arguments:
        product_id = graphene.Int(required=True)

    cart = graphene.Field(CartType)
    success = graphene.Boolean()

    @login_required
    def mutate(root, info, product_id):
        request = info.context
        product = get_object_or_404(Product, id=product_id)
        cart = Cart(request)
        cart.remove(product)

        return RemoveFromCart(
            cart=Query.resolve_cart_detail(root, info),
            success=True
        )


# ------------------------------------------
# D. Clear Entire Cart
# ------------------------------------------
class ClearCart(graphene.Mutation):
    success = graphene.Boolean()

    @login_required
    def mutate(root, info):
        request = info.context
        cart = Cart(request)
        cart.clear()
        return ClearCart(success=True)


# ------------------------------------------
# Root Mutation
# ------------------------------------------
class Mutation(graphene.ObjectType):
    add_to_cart = AddToCart.Field()
    update_cart_quantity = UpdateCartQuantity.Field()
    remove_from_cart = RemoveFromCart.Field()
    clear_cart = ClearCart.Field()