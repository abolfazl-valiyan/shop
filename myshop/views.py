from django.shortcuts import render,get_object_or_404,redirect
from .models import *
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.postgres.search import TrigramSimilarity
from .forms import SearchPost
from django.shortcuts import render
from .models import Product, Category
from django.http import JsonResponse
from .forms import ContactForm

def home(request):
    trending_products = Product.objects.all().order_by('-created')[:8]

    top_products = Product.objects.exclude(new_price=None).order_by('new_price')[:6]

    categories = Category.objects.all()[:5]

    context = {
        'trending_products': trending_products,
        'top_products': top_products,
        'categories': categories,
    }

    return render(request, 'shop/home.html', context)

def product_list(request, category_slug=None):
    category = None
    categories = Category.objects.all()
    products = Product.objects.all()

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    paginator = Paginator(products, 3)
    page = request.GET.get('page')
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    context = {
        'category': category,
        'products': products,
        'categories': categories,
    }
    print("Category slug received:", category_slug)
    return render(request, 'shop/product_list.html', context)



def product_detail(request, id, slug):
    product = get_object_or_404(Product, id=id, slug=slug)

    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'shop/product_detail.html', context)
def content(request):
    return render(request, 'shop/contact.html')
def search(request):
    query = None
    result = []

    if 'query' in request.GET:
        query = request.GET.get('query')

        result1 = list(Product.objects.annotate(
            similarity=TrigramSimilarity('name', query)
        ).filter(similarity__gt=0.1).order_by('-similarity'))

        result2 = list(Product.objects.annotate(
            similarity=TrigramSimilarity('category__name', query)
        ).filter(similarity__gt=0.1).order_by('-similarity'))

        result = result1 + result2

    context = {
        'query': query,
        'result': result
    }
    return render(request, 'shop/search.html', context)



def contact(request):
    if request.method == "POST":
        name = request.POST.get("name")
        surname = request.POST.get("surname")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        if name and surname and email and message:
            ContactMessage.objects.create(
                name=name,
                surname=surname,
                email=email,
                subject=subject,
                message=message
            )
            return JsonResponse({"status": "success"})
        else:
            return JsonResponse({"status": "error"})


    return render(request, "shop/contact.html")
