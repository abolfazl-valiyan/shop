from django.urls import path
from . import views
app_name = 'shop'
urlpatterns = [
    path('', views.home, name='products'),
    path('products/', views.product_list, name='product_list'),
    path('category/<slug:category_slug>/', views.product_list, name='products_by_category'),


    path('product/<int:id>/<slug:slug>/', views.product_detail, name='product_detail'),\
    path('content/',views.content, name='content'),
    path('search/', views.search, name='search'),
    path('send/', views.contact, name='send'),
]
