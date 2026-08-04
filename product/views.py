from django.shortcuts import render, redirect

# Create your views here.

from .models import Product
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import Group
from django.http import HttpResponseForbidden

#  HELPER FUNCTION
def is_admin_or_manager(user):
    return user.groups.filter(name__in=['Admin', 'Manager']).exists()




@login_required
def product_list(request):
    products = Product.objects.all()
    return render(request, 'product/product_list.html', {'products': products})

@login_required
def add_product(request):
    
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("You are not allowed to add products.")
    
    if request.method == 'POST':
        name = request.POST.get('name')
        sku = request.POST.get('sku')
        description = request.POST.get('description')
        category = request.POST.get('category')
        price = request.POST.get('price')

        Product.objects.create(
            name=name,
            sku=sku,
            description=description,
            category=category,
            price=price
        )

        return redirect('product_list')

    return render(request, 'product/add_product.html')

@login_required
def edit_product(request, id):
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("You are not allowed to edit products.")
   
    product = Product.objects.get(id=id)

    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.sku = request.POST.get('sku')
        product.description = request.POST.get('description')
        product.category = request.POST.get('category')
        product.price = request.POST.get('price')

        product.save()
        return redirect('product_list')

    return render(request, 'product/edit_product.html', {'product': product})

@login_required
def delete_product(request, id):
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("You are not allowed to delete products.")
    product = Product.objects.get(id=id)
    product.delete()
    return redirect('product_list')
