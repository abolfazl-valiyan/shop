from django.urls import path
from . import views
app_name = 'orders'
urlpatterns = [
    path('verify-phone/',views.verify_phone,name='verify-phone'),
    path('verify-code/',views.verify_code,name='verify-code'),
    path('logout/', views.logout_view, name='logout'),
    path('create-order/',views.create_order,name='create-order'),
    path('request/',views.send_request,name='send_request'),
    path('verify/',views.verify,name='verify'),
    path('orders-list/',views.order_list,name='orders-list'),
    path('order-details/<int:id>',views.order_details,name='order-details'),
]
