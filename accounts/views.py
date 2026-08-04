from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import Group
from django.db import models


from product.models import Product
from inventory.models import Inventory
from movements.models import Movement
from django.db.models import Sum, F
from datetime import date

from django.contrib.auth.models import User, Group
from django.contrib.auth.decorators import login_required

from django.core.validators import validate_email
from django.core.exceptions import ValidationError

# Created views are here.

def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
 
         # Redirect according to role
            if user.groups.filter(name='Admin').exists():
                return redirect('/admin_dashboard/')
            elif user.groups.filter(name='Manager').exists():
                return redirect('/manager_dashboard/')
            elif user.groups.filter(name='Staff').exists():
                return redirect('/staff_dashboard/')
            elif user.groups.filter(name='Auditor').exists():
                return redirect('/auditor_dashboard/')
            else:
                return redirect('/login/')  # If no role assigned

        else:
            return render(request, 'accounts/login.html', {'error': 'Invalid username or password'})

    return render(request, 'accounts/login.html')


def logout_user(request):
    logout(request)
    return redirect('/login/')


def home(request):
    return render(request, 'accounts/home.html')


def admin_dashboard(request):
    
    if request.method == "POST":
        product_id = request.POST.get("product_id")
        min_stock = request.POST.get("min_stock_level")

        product = Product.objects.get(id=product_id)
        product.min_stock_level = min_stock
        product.save()

        return redirect('admin_dashboard')

    total_products = Product.objects.count()
    total_stock = Inventory.objects.aggregate(total=Sum('quantity'))['total'] or 0
    pending_movements = Movement.objects.filter(status='PENDING').count()
    todays_movements = Movement.objects.filter(created_at__date=date.today()).count()

    low_stock_count = Inventory.objects.filter(
        quantity__lte=F('product__min_stock_level')
    ).count()

    products = Product.objects.all()

    context = {
        "total_products": total_products,
        "total_stock": total_stock,
        "pending_movements": pending_movements,
        "todays_movements": todays_movements,
        "low_stock_count": low_stock_count,
        "products": products, 
    }

    return render(request, "accounts/dashboard/admin_dashboard.html", context)

def manager_dashboard(request):
    total_products = Product.objects.count()
    total_stock = Inventory.objects.aggregate(total=Sum('quantity'))['total'] or 0
    pending_movements = Movement.objects.filter(status='PENDING').count()
    todays_movements = Movement.objects.filter(created_at__date=date.today()).count()
    low_stock_count = Inventory.objects.filter(quantity__lt=5).count()


    context = {
        "total_products": total_products,
        "total_stock": total_stock,
        "pending_movements": pending_movements,
        "todays_movements": todays_movements,
        "low_stock_count": low_stock_count,

    }
    return render(request, "accounts/dashboard/manager_dashboard.html", context)

def staff_dashboard(request):
    return render(request, 'accounts/dashboard/staff_dashboard.html')

def auditor_dashboard(request):
    return render(request, 'accounts/dashboard/auditor_dashboard.html')

# 11/12/25

@login_required
def manage_users(request):
    if not request.user.groups.filter(name="Admin").exists():
        return HttpResponseForbidden("Only Admin can manage users.")

    users = User.objects.all().order_by('username')
    return render(request, "accounts/manage_users.html", {"users": users})

@login_required
def add_user(request):
    if not request.user.groups.filter(name="Admin").exists():
        return HttpResponseForbidden("Only Admin allowed.")

    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        role = request.POST.get("role")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            return render(request, "accounts/add_user.html", {
                "error": "Passwords do not match"
            })

        if User.objects.filter(username=username).exists():
            return render(request, "accounts/add_user.html", {
                "error": "Username already exists"
            })


        try:
            validate_email(email)
        except ValidationError:
            return render(request, "accounts/add_user.html", {
                "error": "Invalid email format"
            })   

        if not email.endswith("@gmail.com"):
             return render(request, "accounts/add_user.html", {
                "error": "Only valid Gmail addresses allowed"
            })         

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        group = Group.objects.get(name=role)
        user.groups.add(group)

        return redirect("manage_users")

    return render(request, "accounts/add_user.html")

@login_required
def edit_user(request, user_id):
    if not request.user.groups.filter(name="Admin").exists():
        return HttpResponseForbidden("Only Admin allowed.")

    user = User.objects.get(id=user_id)

    if request.method == "POST":
        user.username = request.POST.get("username")
        user.email = request.POST.get("email")

        role = request.POST.get("role")
        user.groups.clear()
        user.groups.add(Group.objects.get(name=role))

        user.save()
        return redirect("manage_users")

    return render(request, "accounts/edit_user.html", {"u": user})

@login_required
def delete_user(request, user_id):
    if not request.user.groups.filter(name="Admin").exists():
        return HttpResponseForbidden("Only Admin allowed.")

    User.objects.filter(id=user_id).delete()
    return redirect("manage_users")

@login_required
def reset_password(request, user_id):
    if not request.user.groups.filter(name="Admin").exists():
        return HttpResponseForbidden("Only Admin allowed.")

    user = User.objects.get(id=user_id)

    if request.method == "POST":
        password = request.POST.get("password")
        confirm = request.POST.get("confirm_password")

        if password != confirm:
            return render(request, "accounts/reset_password.html", {
                "u": user,
                "error": "Passwords do not match"
            })

        user.set_password(password)
        user.save()
        return redirect("manage_users")

    return render(request, "accounts/reset_password.html", {"u": user})
