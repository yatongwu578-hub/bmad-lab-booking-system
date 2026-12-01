from zoneinfo import ZoneInfo

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import HttpResponse, HttpResponseBadRequest, HttpResponseForbidden
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import urlencode
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt, csrf_protect
from django.views.decorators.http import require_http_methods, require_safe

from lab_booking.error_pages import present_error

from accounts.policies import can_reserve

from .forms import EquipmentCreateForm, EquipmentEditForm, EquipmentStatusForm
from .models import EquipmentStatus
from .services import (
    EquipmentCreationFailed,
    EquipmentCreationUnknown,
    EquipmentEditFailed,
    EquipmentEditUnknown,
    EquipmentNumberConflict,
    EquipmentStatusFailed,
    EquipmentStatusUnknown,
    change_equipment_status,
    create_equipment,
    edit_equipment,
    get_equipment_detail,
    get_equipment_history,
    is_equipment_admin,
    list_equipment,
)


BEIJING = ZoneInfo("Asia/Shanghai")


def _affected_reservations_url(number):
    return reverse("admin-reservation-list") + "?" + urlencode({"equipment": number})


@never_cache
@require_safe
@login_required
def equipment_catalog(request):
    try:
        equipment_items = list_equipment(request.user)
    except PermissionDenied:
        return present_error(HttpResponseForbidden("无权查看设备资料。"))
    return render(
        request,
        "equipment/catalog.html",
        {"account": request.user, "equipment_items": equipment_items},
    )


@never_cache
@require_safe
@login_required
def equipment_detail(request, pk):
    try:
        equipment = get_equipment_detail(request.user, pk)
    except PermissionDenied:
        return present_error(HttpResponseForbidden("无权查看设备资料。"))
    if equipment is None:
        return render(request, "equipment/not_found.html", {"account": request.user}, status=404)
    admin = is_equipment_admin(request.user)
    return render(
        request,
        "equipment/detail.html",
        {
            "account": request.user, "equipment": equipment,
            "occupancy_pk": pk,
            "edit_pk": pk if admin else None,
            "affected_url": _affected_reservations_url(equipment["number"]) if admin else None,
            "reserve_pk": pk if can_reserve(request.user) else None,
        },
    )


def require_equipment_admin(user):
    if not is_equipment_admin(user):
        raise PermissionDenied


@never_cache
@require_http_methods(["GET", "POST"])
@login_required
def create_equipment_view(request):
    require_equipment_admin(request.user)
    form = EquipmentCreateForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            equipment = create_equipment(request.user, form.cleaned_data)
        except EquipmentNumberConflict:
            form.add_error("number", "该设备编号已存在。")
        except EquipmentCreationUnknown:
            return render(request, "equipment/create_result.html", {"unknown": True}, status=503)
        except EquipmentCreationFailed:
            return render(request, "equipment/create_result.html", {"failed": True}, status=503)
        else:
            return render(request, "equipment/create_result.html", {"equipment": equipment}, status=201)
    return render(
        request,
        "equipment/create_form.html",
        {"form": form, "initial_status": EquipmentStatus.AVAILABLE.label},
    )


@never_cache
@require_http_methods(["GET", "POST"])
@login_required
def edit_equipment_view(request, pk):
    require_equipment_admin(request.user)
    context = {"account": request.user, "equipment_pk": pk}
    if request.method == "POST":
        form = EquipmentEditForm(request.POST, request.FILES)
        if form.is_valid():
            try:
                saved = edit_equipment(request.user, pk, form.cleaned_data)
            except EquipmentEditUnknown:
                return render(request, "equipment/edit_result.html", {**context, "unknown": True}, status=503)
            except EquipmentEditFailed:
                return render(request, "equipment/edit_result.html", context, status=503)
            if saved:
                return redirect("equipment-detail", pk=pk)
            return render(request, "equipment/not_found.html", context, status=404)

    equipment = get_equipment_detail(request.user, pk)
    if equipment is None:
        return render(request, "equipment/not_found.html", context, status=404)
    if request.method == "GET":
        form = EquipmentEditForm(initial=equipment)
    return render(
        request,
        "equipment/edit_form.html",
        {**context, "form": form, "equipment": equipment},
        status=200 if request.method == "GET" else 400,
    )


@never_cache
@require_http_methods(["GET", "POST"])
@csrf_exempt
def equipment_status_view(request, pk):
    # Django's CSRF check reads request.POST and raises BadRequest on a
    # non-UTF-8 URL-encoded POST. Reject it here without parsing. Every
    # request that can reach the status operation goes through csrf_protect.
    if (request.method == "POST" and request.content_type == "application/x-www-form-urlencoded"
            and request.content_params.get("charset", "utf-8").lower() != "utf-8"):
        return present_error(HttpResponseBadRequest("设备状态请求格式无效。"))
    return _equipment_status_with_csrf(request, pk)


@csrf_protect
@login_required
def _equipment_status_with_csrf(request, pk):
    require_equipment_admin(request.user)
    context = {"account": request.user, "equipment_pk": pk}
    if request.GET:
        return present_error(HttpResponseBadRequest("设备状态请求格式无效。"))
    if request.method == "GET":
        equipment = get_equipment_detail(request.user, pk)
        if equipment is None:
            return render(request, "equipment/not_found.html", context, status=404)
        return render(request, "equipment/status_form.html", {
            **context, "equipment": equipment, "form": EquipmentStatusForm(),
        })

    form = EquipmentStatusForm.from_request(request)
    if form is None or not form.is_valid():
        return present_error(HttpResponseBadRequest("设备状态请求格式无效，或未选择合法的目标状态。"))
    try:
        result = change_equipment_status(request.user, pk, form.cleaned_data["status"])
    except EquipmentStatusUnknown:
        return render(request, "equipment/status_result.html", {**context, "unknown": True}, status=503)
    except EquipmentStatusFailed:
        return render(request, "equipment/status_result.html", context, status=503)
    if result is None:
        return render(request, "equipment/not_found.html", context, status=404)
    return render(request, "equipment/status_result.html", {
        **context, "result": result,
        "affected_url": _affected_reservations_url(result.number) if result.changed else None,
    })


def _display_equipment_history(entry):
    return dict(
        entry,
        before_label=EquipmentStatus(entry["before_status"]).label,
        after_label=EquipmentStatus(entry["after_status"]).label,
        recorded_text=entry["recorded_at"].astimezone(BEIJING).replace(tzinfo=None).isoformat(sep=" "),
        decision_text=entry["decision_at"].astimezone(BEIJING).replace(tzinfo=None).isoformat(sep=" "),
    )


@never_cache
@require_safe
@login_required
def equipment_history_view(request, pk):
    require_equipment_admin(request.user)
    if request.GET:
        return present_error(HttpResponseBadRequest("设备状态历史请求格式无效。"))
    context = {"account": request.user, "equipment_pk": pk}
    try:
        record = get_equipment_history(request.user, pk)
    except EquipmentStatusFailed:
        return present_error(HttpResponse("暂时无法读取设备状态历史。", status=503))
    if record is None:
        return render(request, "equipment/not_found.html", context, status=404)
    equipment, history = record
    return render(request, "equipment/history.html", {
        **context, "equipment": equipment, "history": [_display_equipment_history(entry) for entry in history],
    })
