from django.urls import path
from . import views

urlpatterns = [
    path('categories', views.CategoryView.as_view()),
    path('menu-items', views.MenuItemView.as_view()),
    path('menu-items/<int:pk>', views.SingleMenuItemView.as_view()),

    path('groups/manager/users', views.managers),
    path('groups/delivery-crew/users', views.delivery_crew),

    path('cart/menu-items', views.cart),

    path('orders', views.orders),
    path('orders/<int:pk>', views.order_detail),
]
