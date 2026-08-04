from django.shortcuts import render, redirect

# Create your views here.

from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from product.models import Product
from .models import Inventory
from django.contrib.auth.models import Group

def is_admin_or_manager(user):
    return user.groups.filter(name__in=['Admin', 'Manager']).exists()


@login_required
def inventory_list(request):
    inventory = Inventory.objects.all()
    return render(request, 'inventory/inventory_list.html', {'inventory': inventory})


@login_required
def add_stock(request):
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("Only Admin/Manager can add stock.")

    products = Product.objects.all()

    if request.method == 'POST':
        product_id = request.POST.get('product')
        qty = int(request.POST.get('quantity'))

        inv, created = Inventory.objects.get_or_create(product_id=product_id)
        inv.quantity += qty
        inv.save()

        return redirect('inventory_list')

    return render(request, 'inventory/add_stock.html', {'products': products})


@login_required
def remove_stock(request):
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("Only Admin/Manager can remove stock.")

    products = Product.objects.all()

    if request.method == 'POST':
        product_id = request.POST.get('product')
        qty = int(request.POST.get('quantity'))

        inv = Inventory.objects.get(product_id=product_id)

        if qty > inv.quantity:
            return HttpResponseForbidden("Cannot remove more than available stock.")

        inv.quantity -= qty
        inv.save()

        return redirect('inventory_list')

    return render(request, 'inventory/remove_stock.html', {'products': products})
