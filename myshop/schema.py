import graphene
from graphene_django import DjangoObjectType
from django.shortcuts import get_object_or_404
from django.db.models import Sum, F, ExpressionWrapper, FloatField
from django.contrib.postgres.search import TrigramSimilarity
from .models import Category, Product, Image, ProductFeature, ContactMessage


# ==========================================
# 1. GRAPHQL TYPES
# ==========================================
class CategoryType(DjangoObjectType):
    class Meta:
        model = Category
        fields = ('id', 'name', 'slug', 'image', 'products')


class ImageType(DjangoObjectType):
    class Meta:
        model = Image
        fields = ('id', 'image_file', 'title', 'Description', 'created')


class ProductFeatureType(DjangoObjectType):
    class Meta:
        model = ProductFeature
        fields = ('id', 'name', 'value')


class ProductType(DjangoObjectType):
    class Meta:
        model = Product
        fields = (
            'id',
            'category',
            'name',
            'slug',
            'description',
            'inventory',
            'weight',
            'price',
            'off',
            'new_price',
            'created',
            'updated',
            'images',
            'features',
        )


class ContactMessageType(DjangoObjectType):
    class Meta:
        model = ContactMessage
        fields = ('id', 'name', 'surname', 'email', 'subject', 'message', 'created_at')


# ==========================================
# 2. QUERIES
# ==========================================
class Query(graphene.ObjectType):
    # Category Queries
    all_categories = graphene.List(
        CategoryType,
        limit=graphene.Int(required=False),
        description="Retrieve product categories with optional limit"
    )
    category_by_slug = graphene.Field(
        CategoryType,
        slug=graphene.String(required=True),
        description="Get category details by slug"
    )

    # Product Queries
    all_products = graphene.List(
        ProductType,
        category_slug=graphene.String(required=False),
        search=graphene.String(required=False),
        description="Retrieve products with optional category filter or search"
    )
    trending_products = graphene.List(
        ProductType,
        limit=graphene.Int(default_value=8),
        description="Top selling products based on total order quantity"
    )
    top_discounted_products = graphene.List(
        ProductType,
        limit=graphene.Int(default_value=6),
        description="Products with the highest discount amount"
    )
    product_detail = graphene.Field(
        ProductType,
        id=graphene.Int(required=True),
        slug=graphene.String(required=True),
        description="Get product details using ID and Slug"
    )
    related_products = graphene.List(
        ProductType,
        product_id=graphene.Int(required=True),
        limit=graphene.Int(default_value=4),
        description="Get related products in the same category"
    )

    # ------------------------------------------
    # Resolvers
    # ------------------------------------------
    def resolve_all_categories(root, info, limit=None):
        queryset = Category.objects.all()
        if limit:
            return queryset[:limit]
        return queryset

    def resolve_category_by_slug(root, info, slug):
        return get_object_or_404(Category, slug=slug)

    def resolve_all_products(root, info, category_slug=None, search=None):
        queryset = Product.objects.select_related('category').prefetch_related('images', 'features').all()

        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        if search:
            # Trigram Similarity matching your views.py search logic
            p1 = queryset.annotate(similarity=TrigramSimilarity('name', search)).filter(similarity__gt=0.1)
            p2 = queryset.annotate(similarity=TrigramSimilarity('category__name', search)).filter(similarity__gt=0.1)
            return (p1 | p2).order_by('-similarity')

        return queryset

    def resolve_trending_products(root, info, limit):
        return Product.objects.annotate(
            sold_count=Sum('order_items__quantity')
        ).order_by('-sold_count')[:limit]

    def resolve_top_discounted_products(root, info, limit):
        return Product.objects.annotate(
            discount=ExpressionWrapper(F('price') - F('new_price'), FloatField())
        ).exclude(new_price=None).order_by('-discount')[:limit]

    def resolve_product_detail(root, info, id, slug):
        return get_object_or_404(Product, id=id, slug=slug)

    def resolve_related_products(root, info, product_id, limit):
        product = get_object_or_404(Product, id=product_id)
        return Product.objects.filter(category=product.category).exclude(id=product.id)[:limit]


# ==========================================
# 3. MUTATIONS
# ==========================================
class CreateContactMessage(graphene.Mutation):
    class Arguments:
        name = graphene.String(required=True)
        surname = graphene.String(required=True)
        email = graphene.String(required=True)
        subject = graphene.String(required=False)
        message = graphene.String(required=True)

    contact_message = graphene.Field(ContactMessageType)
    success = graphene.Boolean()

    def mutate(root, info, name, surname, email, message, subject=""):
        contact = ContactMessage.objects.create(
            name=name,
            surname=surname,
            email=email,
            subject=subject,
            message=message
        )
        return CreateContactMessage(contact_message=contact, success=True)


class Mutation(graphene.ObjectType):
    create_contact_message = CreateContactMessage.Field()