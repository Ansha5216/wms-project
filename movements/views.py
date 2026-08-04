from django.shortcuts import render, redirect, get_object_or_404

# Create your views here.
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.utils.timezone import now

from product.models import Product
from inventory.models import Inventory
from .models import Movement

def is_admin_or_manager(user):
    return user.groups.filter(name__in=['Admin', 'Manager','Auditor']).exists()


@login_required
def request_movement(request):

    if request.user.groups.first().name != "Staff":
        return HttpResponseForbidden("Only Staff can request movements.")

    products = Product.objects.all()

    if request.method == "POST":
        product_id = request.POST.get('product')
        movement_type = request.POST.get('movement_type')
        quantity = int(request.POST.get('quantity', 0))
        note = request.POST.get('note')

        inventory = Inventory.objects.filter(product_id=product_id).first()

        # ---- STOCK VALIDATION ----
        if movement_type == "OUT":
            if not inventory:
                return render(request, "movement/request_movement.html", {
                    "products": products,
                    "error": "No inventory record found for this product."
                })

            if quantity > inventory.quantity:
                return render(request, "movement/request_movement.html", {
                    "products": products,
                    "error": "You cannot move more than available stock"
                })

        # ---- SAVE REQUEST ----
        Movement.objects.create(
            product_id=product_id,
            movement_type=movement_type,
            quantity=quantity,
            party_name=request.POST.get('party_name'),
            invoice_number=request.POST.get('invoice_number'),
            amount=request.POST.get('amount'),
            note=note,
            requested_by=request.user
        )

        return redirect('staff_dashboard')

    return render(request, "movement/request_movement.html", {
        "products": products
    })


@login_required
def pending_movements(request):
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("Only Admin/Manager can view this.")

    movements = Movement.objects.filter(status="PENDING")
    return render(request, "movement/pending_movements.html", {"movements": movements})

@login_required
def approve_movement(request, id):
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("Only Admin/Manager can approve.")

    move = get_object_or_404(Movement, id=id)
    inventory, created = Inventory.objects.get_or_create(product=move.product)

    # Update stock
    if move.movement_type == "IN":
        inventory.quantity += move.quantity
    else:
        if move.quantity > inventory.quantity:
            return HttpResponseForbidden("Not enough stock.")
        inventory.quantity -= move.quantity

    inventory.save()

    # update movement
    move.status = "APPROVED"
    move.approved_by = request.user
    move.approved_at = now()
    move.save()

    return redirect('pending_movements')

@login_required
def reject_movement(request, id):
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("Only Admin/Manager can reject.")

    move = get_object_or_404(Movement, id=id)
    move.status = "REJECTED"
    move.approved_by = request.user
    move.approved_at = now()
    move.save()

    return redirect('pending_movements')


@login_required
def movement_history(request):
    # Staff → only their movements
    if request.user.groups.filter(name="Staff").exists():
        movements = Movement.objects.filter(requested_by=request.user).order_by('-created_at')

    # Auditor → full history (read-only)
    elif request.user.groups.filter(name="Auditor").exists():
        movements = Movement.objects.all().order_by('-created_at')

    # Admin + Manager → full history
    else:
        movements = Movement.objects.all().order_by('-created_at')

    return render(request, "movement/movement_history.html", {"movements": movements})

@login_required
def reports_dashboard(request):
    # is next line may not define ka error aa raha tha so quick fix se ignore kr diya
    if not is_admin_or_manager(request.user): # type: ignore
        return HttpResponseForbidden("You are not allowed to view reports.")
    
    report_type = request.GET.get('report_type')
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    movement_type = request.GET.get('movement_type')

    data = None

    # INVENTORY REPORT
    if report_type == "inventory":
        data = Inventory.objects.all()

    # MOVEMENT REPORT
    elif report_type == "movements":
        data = Movement.objects.all().order_by('-created_at')

        # Date filter apply (ONLY IF date chosen)
        if start_date:
            data = data.filter(created_at__date__gte=start_date)
        if end_date:
            data = data.filter(created_at__date__lte=end_date)
        if movement_type:
            data = data.filter(movement_type=movement_type)    

    return render(request, 'reports/reports_dashboard.html', {
        "report_type": report_type,
        "data": data,
    })


# DOWNLOAD CSV FILE------
import csv
from django.http import HttpResponse

@login_required
def download_inventory_csv(request):
    
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("Not allowed.")
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="inventory_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Product', 'Quantity', 'Last Updated'])

    for item in Inventory.objects.all():
        writer.writerow([item.product.name, item.quantity, item.last_updated])

    return response


@login_required
def download_movement_csv(request):
    
    if not is_admin_or_manager(request.user):
        return HttpResponseForbidden("Not allowed.")
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="movement_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Product', 'Type', 'Quantity', 'Status', 'Requested By', 'Requested At'])

    movements = Movement.objects.all().order_by('-created_at')

    start = request.GET.get("start_date")
    end = request.GET.get("end_date")
    movement_type = request.GET.get('movement_type')

    if start:
        movements = movements.filter(created_at__date__gte=start)
    if end:
        movements = movements.filter(created_at__date__lte=end)
    if movement_type:
        movements = movements.filter(movement_type=movement_type)    



    for m in movements:
        writer.writerow([
            m.product.name,
            m.movement_type,
            m.quantity,
            m.status,
            m.requested_by,
            m.created_at,
        ])

    return response

