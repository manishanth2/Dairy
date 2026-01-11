from django.contrib import admin
from .models import DairyOrder, User, Order, OrderItem


@admin.register(DairyOrder)
class DairyOrderAdmin(admin.ModelAdmin):
	list_display = ('id', 'name', 'product', 'quantity', 'price')
	search_fields = ('name', 'product')


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
	list_display = ('id', 'name', 'email', 'phone')
	search_fields = ('name', 'email')