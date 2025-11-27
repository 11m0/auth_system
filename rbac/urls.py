from django.urls import path

from rbac.views import AccessRuleListView, AccessRuleDetailView

urlpatterns = [
    path("rbac/rules/", AccessRuleListView.as_view(), name="rbac-rules"),
    path("rbac/rules/<int:pk>/", AccessRuleDetailView.as_view(), name="rbac-rule-detail"),
]
