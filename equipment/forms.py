import re
from urllib.parse import parse_qsl

from django import forms
from django.core.exceptions import RequestDataTooBig
from django.http.request import RawPostDataException, UnreadablePostError
from django.middleware.csrf import CSRF_SECRET_LENGTH, CSRF_TOKEN_LENGTH
from django.utils.datastructures import MultiValueDict

from .models import Equipment, EquipmentStatus
from .services import EQUIPMENT_EDIT_FIELDS


class EquipmentCreateForm(forms.Form):
    number = Equipment._meta.get_field("number").formfield()
    name = Equipment._meta.get_field("name").formfield()
    category = Equipment._meta.get_field("category").formfield()
    location = Equipment._meta.get_field("location").formfield()
    description = Equipment._meta.get_field("description").formfield()


class EquipmentEditForm(forms.Form):
    name = Equipment._meta.get_field("name").formfield(label="名称")
    category = Equipment._meta.get_field("category").formfield(label="类别")
    location = Equipment._meta.get_field("location").formfield(label="位置")
    description = Equipment._meta.get_field("description").formfield(label="说明", strip=False)

    def clean(self):
        cleaned = super().clean()
        submitted = self.data.keys() | self.files.keys()
        errors = []
        if "number" in submitted:
            errors.append("设备编号不可修改。")
        if "status" in submitted:
            errors.append("设备状态不可在此修改。")
        if submitted - {*EQUIPMENT_EDIT_FIELDS, "csrfmiddlewaretoken", "number", "status"} or self.files:
            errors.append("提交包含不允许的字段。")
        if isinstance(self.data, MultiValueDict) and any(len(values) != 1 for _, values in self.data.lists()):
            errors.append("提交包含重复字段。")
        if "description" not in submitted:
            errors.append("请提交说明字段，内容可留空。")
        if errors:
            raise forms.ValidationError(errors)
        return cleaned


class EquipmentStatusForm(forms.Form):
    status = forms.ChoiceField(
        label="目标状态", choices=[("", "请选择目标状态"), *EquipmentStatus.choices],
    )

    @classmethod
    def from_request(cls, request):
        # Django authenticates CSRF. Separately enforce the native form wire format
        # before targeting a device or starting any transaction.
        if (request.content_type != "application/x-www-form-urlencoded"
                or request.content_params.get("charset", "utf-8").lower() != "utf-8"):
            return None
        try:
            body = request.body
            if re.search(rb"%(?![0-9A-Fa-f]{2})", body):
                return None
            parts = parse_qsl(body.decode("utf-8"), keep_blank_values=True, strict_parsing=True,
                              encoding="utf-8", errors="strict", max_num_fields=2)
        except (RawPostDataException, UnreadablePostError, RequestDataTooBig, ValueError):
            return None
        data = dict(parts)
        if len(parts) != 2 or data.keys() != {"status", "csrfmiddlewaretoken"}:
            return None
        token = data["csrfmiddlewaretoken"]
        if len(token) not in (CSRF_SECRET_LENGTH, CSRF_TOKEN_LENGTH) or not re.fullmatch(r"[A-Za-z0-9]+", token):
            return None
        return cls(data)
