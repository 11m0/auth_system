from django.urls import path

from mock.views import ProductsMockView, OrdersMockView

urlpatterns = [
    path("products/", ProductsMockView.as_view(), name="products-mock"),
    path("orders/", OrdersMockView.as_view(), name="orders-mock"),
]
