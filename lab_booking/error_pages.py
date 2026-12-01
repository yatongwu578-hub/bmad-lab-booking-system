"""Presentation for explicit HTTP errors and the bare method rejection."""

from django.http import HttpResponseNotAllowed
from django.template.loader import render_to_string


TITLES = {
    400: "请求格式无效",
    403: "没有访问权限",
    405: "不支持此请求方式",
    503: "暂时无法读取信息",
}


def present_error(response, message=None):
    """Replace only the original HTML body, preserving status and response metadata."""
    if message is None:
        message = response.content.decode(response.charset)
    response.content = render_to_string("ui/error.html", {
        "error_code": response.status_code,
        "error_title": TITLES[response.status_code],
        "error_message": message,
    })
    if response.has_header("Content-Length"):
        response["Content-Length"] = str(len(response.content))
    return response


def present_method_errors(get_response):
    def middleware(request):
        response = get_response(request)
        if isinstance(response, HttpResponseNotAllowed) and not response.content:
            return present_error(response, "此页面不接受所用的请求方式。请通过系统提供的操作入口继续。")
        return response
    return middleware
