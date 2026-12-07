from django.contrib import admin
from django.urls import path,include
# pyrefly: ignore [missing-import]
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    path(
        'equipments/',
        views.equipments,
        name='equipments'
    ),


     path(
        'login/',
        views.customer_login,
        name='customer_login'
    ),

    path(
        'register/',
        views.customer_register,
        name='customer_register'
    ),

    path(
        'logout/',
        views.customer_logout,
        name='customer_logout'
    ),

    path(
        'booking/<int:id>/',
        views.create_booking,
        name='create_booking'
    ),

    path(
    'my-bookings/',
    views.my_bookings,
    name='my_bookings'
    ),

    path(
    'booking/cancel/<int:id>/',
    views.cancel_booking,
    name='cancel_booking'
    ),

    path(
    'payment/<int:id>/',
    views.payment,
    name='payment'
    ),

path(
    'admin-login/',
    views.admin_login,
    name='admin_login'
    ),

path(
    'admin-dashboard/',
    views.admin_dashboard,
    name='admin_dashboard'
    ),

path(
    'admin-bookings/',
    views.admin_bookings,
    name='admin_bookings'
    ),

path(
    'admin-equipment/',
    views.admin_equipment,
    name='admin_equipment'
    ),

path(
    'admin-equipment/add/',
    views.add_equipment,
    name='add_equipment'
    ),

path(
    'admin-equipment/edit/<int:id>/',
    views.edit_equipment,
    name='edit_equipment'
    ),

path(
    'admin-equipment/delete/<int:id>/',
    views.delete_equipment,
    name='delete_equipment'
    ),

path(
    'about/',
    views.about,
    name='about'
    ),

path(
    'contact/',
    views.contact,
    name='contact'
    ),

    path(
    'admin-messages/',
    views.admin_messages,
    name='admin_messages'
    ),


]