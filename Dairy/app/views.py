from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from decimal import Decimal, InvalidOperation
from django.db import IntegrityError
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
import random
import time
from django.core.mail import send_mail
from django.conf import settings

from .models import DairyOrder, Order, OrderItem, User


def home(request):
    products = DairyOrder.objects.all()
    return render(request, "home.html", {"products": products})


def save_dairy(request):
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        product = request.POST.get("product", "").strip()
        try:
            quantity = int(request.POST.get("quantity", 1))
        except (ValueError, TypeError):
            quantity = 1
        try:
            price = Decimal(request.POST.get("price", "0.00"))
        except (InvalidOperation, TypeError):
            price = Decimal('0.00')

        image = request.FILES.get('image')

        DairyOrder.objects.create(
            name=name,
            product=product,
            quantity=quantity,
            price=price,
            image=image
        )

        return redirect('product_list')

    return render(request, "register.html")


def product_list(request):
    products = DairyOrder.objects.all()
    return render(request, "product_list.html", {"products": products})


def user_register(request):
    if request.method == "POST":
        username = request.POST.get("name", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        phone = request.POST.get("phone", "").strip()

        if not username or not email or not password:
            return render(request, "user_register.html", {"error": "Please fill all required fields."})

        if User.objects.filter(email=email).exists():
            return render(request, "user_register.html", {"error": "Email already registered."})

        try:
            hashed = make_password(password)
            user = User.objects.create(
                name=username,
                email=email,
                password=hashed,
                phone=phone
            )
        except IntegrityError:
            return render(request, "user_register.html", {"error": "Unable to register user. Try again."})

        otp = str(random.randint(100000, 999999))
        request.session['otp_code'] = otp
        request.session['otp_user_id'] = user.id
        request.session['otp_expires'] = int(time.time()) + 300  # 5 minutes
        request.session['otp_attempts'] = 0
        _send_otp_email(request, email, otp)

        return redirect('otp')

    return render(request, "user_register.html")


def login(request):
    if request.method == "POST":
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return render(request, "login.html", {"error": "Invalid credentials"})

        if not check_password(password, user.password):
            return render(request, "login.html", {"error": "Invalid credentials"})

    
        request.session['user_id'] = user.id
        request.session['user_email'] = user.email
        return redirect('home')

    return render(request, "login.html")


def logout(request):
    request.session.flush()
    return redirect('login')


def add_to_cart(request, pid):
    try:
        product = DairyOrder.objects.get(pk=pid)
    except DairyOrder.DoesNotExist:
        messages.error(request, "Product not found.")
        return redirect('product_list')

    cart = request.session.get('cart', {})
    pid_str = str(pid)
    cart[pid_str] = cart.get(pid_str, 0) + 1

    request.session['cart'] = cart
    return redirect('cart')




def cart_page(request):
    cart = request.session.get('cart', {})
    items = []
    total = Decimal('0.00')
    for pid_str, quantity in cart.items():
        try:
            pid = int(pid_str)
        except (ValueError, TypeError):
            continue

        try:
            product = DairyOrder.objects.get(id=pid)
        except DairyOrder.DoesNotExist:
            
            continue

        amount = product.price * quantity
        total += amount
        items.append({
            'product': product,
            'quantity': quantity,
            'amount': amount
        })

    return render(request, 'cart.html', {'items': items, 'total': total})


def remove_from_cart(request, pid):
    cart = request.session.get('cart', {})
    pid_str = str(pid)
    if pid_str in cart:
        del cart[pid_str]
        request.session['cart'] = cart

    return redirect('cart')

def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.error(request, "Your cart is empty.")
        return redirect('cart')

    items = []
    total = 0
    for pid,quantity in cart.items():
        product = DairyOrder.objects.get(id=pid)
        amount = product.price * quantity
        total += amount
        items.append({
            'product': product,
            'quantity': quantity,
            'amount': amount
        })
    return render(request, 'checkout.html', {'items': items, 'total': total})
def place_order(request):
    if request.method == "POST":
        cart = request.session.get('cart', {})
        if not cart:
            return redirect('cart')
        user_id = request.session.get('user_id')
        user = User.objects.get(id=user_id)
        total = 0
        for pid,quantity in cart.items():
            product = DairyOrder.objects.get(id=pid)
            amount = product.price * quantity
            total += amount
        order=Order.objects.create(
            user=user,
            total=amount,
            status='Pending'
        )

        for pid, quantity in cart.items():
            product = DairyOrder.objects.get(id=pid)
            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=product.price
            )

        request.session['cart'] = {}
        return render(request, 'order_success.html', {'order': order})          
    return redirect('cart') 
def order_success(request):
    return render(request, 'order_success.html')
def my_orders(request):
    user_id = request.session.get('user_id')
    orders = Order.objects.filter(user_id=user_id).order_by('-id')
    return render(request, 'my_orders.html', {'orders': orders})

OTP_EXPIRY_SECONDS = 300
OTP_MAX_ATTEMPTS = 3


def _otp_pending(request):
    return bool(request.session.get('otp_code') and request.session.get('otp_user_id'))


def _clear_otp(request):
    for k in ('otp_code', 'otp_user_id', 'otp_expires', 'otp_attempts'):
        request.session.pop(k, None)


def _send_otp_email(request, to_email, otp):
    subject = "Your verification code"
    message = f"Your verification code is: {otp}"
    from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', None)
    try:
        send_mail(subject, message, from_email, [to_email], fail_silently=False)
        messages.success(request, "Verification code sent to your email.")
        return True
    except Exception:
        messages.info(request, f"(Dev) Verification code: {otp}")
        return False


def otp_page(request):
    if not _otp_pending(request):
        messages.info(request, "No OTP pending. Please register or login.")
        return redirect('user_register')
    return render(request, 'Otp.html')


def login_otp(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        if not email:
            return render(request, 'otp_login.html', {'error': 'Please provide your email.'})

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return render(request, 'otp_login.html', {'error': 'Email not registered. Please sign up.'})
        otp = f"{random.randint(0, 999999):06d}"
        request.session['otp_code'] = otp
        request.session['otp_user_id'] = user.id
        request.session['otp_expires'] = int(time.time()) + OTP_EXPIRY_SECONDS
        request.session['otp_attempts'] = 1

        _send_otp_email(request, user.email, otp)
        return redirect('otp')

    return render(request, 'otp_login.html')


def verify_otp(request):
    if request.method != 'POST':
        return redirect('otp')

    otp_parts = [request.POST.get(f'otp{i}') for i in range(1, 7)]
    if not all(otp_parts):
        messages.error(request, 'Please enter the complete 6-digit code.')
        return redirect('otp')

    entered = ''.join(ch for ch in otp_parts)
    stored = request.session.get('otp_code')
    expires = request.session.get('otp_expires', 0)
    attempt = request.session.get('otp_attempts', 0)

    if int(time.time()) > int(expires):
        messages.error(request, 'OTP expired. Please resend the code.')
        return redirect('otp')

    if attempt >= 3:
        messages.error(request, 'Too many attempts. Please resend the code.')
        return redirect('otp')

    if entered == stored:
        user_id = request.session.get('otp_user_id')
        if user_id:
            request.session['user_id'] = user_id
            try:
                request.session['user_email'] = User.objects.get(id=user_id).email
            except User.DoesNotExist:
                pass

        for k in ('otp_code', 'otp_user_id', 'otp_expires', 'otp_attempts'):
            if k in request.session:
                del request.session[k]

        messages.success(request, 'Account verified and logged in.')
        return redirect('home')

    request.session['otp_attempts'] = attempt + 1
    messages.error(request, 'Invalid code. Please try again.')
    return redirect('otp')


def resend_otp(request):
    
    user_id = request.session.get('otp_user_id')
    if not user_id:
        messages.info(request, 'No pending OTP to resend.')
        return redirect('user_register')

    otp = f"{random.randint(0, 999999):06d}"
    request.session['otp_code'] = otp
    request.session['otp_expires'] = int(time.time()) + OTP_EXPIRY_SECONDS
    request.session['otp_attempts'] = 0

    try:
        user = User.objects.get(id=user_id)
        _send_otp_email(request, user.email, otp)
    except User.DoesNotExist:
        messages.info(request, f'New verification code: {otp}')

    return redirect('otp')
