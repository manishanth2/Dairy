from django.urls import path
from app import views

urlpatterns = [
    path('', views.home, name='home'),
    path('save/', views.save_dairy, name='save_dairy'),
    path('product_list/', views.product_list, name='product_list'),
    path('user_register/', views.user_register, name='user_register'),
    path('login/otp/', views.login_otp, name='login_otp'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),   
    path('add_to_cart/<int:pid>/',views.add_to_cart,name='add_to_cart'),
    path('cart/',views.cart_page,name='cart'),
    path('remove_from_cart/<int:pid>/',views.remove_from_cart,name='remove_from_cart'),
    path('checkout/',views.checkout,name='checkout'),
    path('place_order/',views.place_order,name='place_order'),
    path('order_success/',views.order_success,name='order_success'),
    path('my_orders/',views.my_orders,name='my_orders'),
    path('otp/', views.otp_page, name='otp'),
    path('verify_otp/', views.verify_otp, name='verify_otp'),
    path('resend_otp/', views.resend_otp, name='resend_otp'),
]
