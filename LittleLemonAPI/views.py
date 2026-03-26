from django.shortcuts import render

# Create your views here.
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth.models import User, Group

from .models import *
from .serializers import *
from .permissions import *
class CategoryView(generics.ListCreateAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAuthenticated]
class MenuItemView(generics.ListCreateAPIView):
    serializer_class = MenuItemSerializer

    def get_queryset(self):
        queryset = MenuItem.objects.all()
        category = self.request.query_params.get('category')
        ordering = self.request.query_params.get('ordering')
        if category:
            queryset = queryset.filter(category__title=category)
        if ordering:
            queryset = queryset.order_by(ordering)
        return queryset

    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsManager()]
        return [IsAuthenticated()]
class SingleMenuItemView(generics.RetrieveUpdateDestroyAPIView):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer

    def get_permissions(self):
        if self.request.method in ['PUT', 'PATCH', 'DELETE']:
            return [IsManager()]
        return [IsAuthenticated()]
    
@api_view(['GET', 'POST'])
@permission_classes([IsManager])
def managers(request):
    group = Group.objects.get(name='Manager')
    if request.method == 'GET':
        return Response(group.user_set.values())
    user = User.objects.get(username=request.data['username'])
    group.user_set.add(user)
    return Response(status=201)
@api_view(['GET', 'POST'])
@permission_classes([IsManager])
def delivery_crew(request):
    group = Group.objects.get(name='Delivery crew')
    if request.method == 'GET':
        return Response(group.user_set.values())
    user = User.objects.get(username=request.data['username'])
    group.user_set.add(user)
    return Response(status=201)
@api_view(['GET', 'POST', 'DELETE'])
@permission_classes([IsAuthenticated])
def cart(request):
    if request.method == 'GET':
        items = Cart.objects.filter(user=request.user)
        return Response(CartSerializer(items, many=True).data)

    if request.method == 'POST':
        serializer = CartSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data, status=201)

    Cart.objects.filter(user=request.user).delete()
    return Response(status=200)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def orders(request):
    if request.method == 'GET':
        if request.user.groups.filter(name='Manager'):
            orders = Order.objects.all()
        elif request.user.groups.filter(name='Delivery crew'):
            orders = Order.objects.filter(delivery_crew=request.user)
        else:
            orders = Order.objects.filter(user=request.user)
        return Response(OrderSerializer(orders, many=True).data)

    cart_items = Cart.objects.filter(user=request.user)
    total = sum(item.menuitem.price * item.quantity for item in cart_items)
    order = Order.objects.create(user=request.user, total=total)
    for item in cart_items:
        OrderItem.objects.create(
            order=order,
            menuitem=item.menuitem,
            quantity=item.quantity,
            price=item.menuitem.price
        )
    cart_items.delete()
    return Response(OrderSerializer(order).data, status=201)
@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def order_detail(request, pk):
    order = Order.objects.get(pk=pk)

    if request.method == 'GET':
        return Response(OrderSerializer(order).data)

    if request.user.groups.filter(name='Delivery crew'):
        order.status = request.data['status']
        order.save()
        return Response(status=200)

    if request.user.groups.filter(name='Manager'):
        order.delivery_crew_id = request.data.get('delivery_crew')
        order.status = request.data.get('status', order.status)
        order.save()
        return Response(status=200)

    return Response(status=403)
