from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.user_login, name='login'),
    path('register/', views.user_register, name='register'),
    path('logout/', views.user_logout, name='logout'),
    path('add/', views.add_record, name='add_record'),
    path('records/', views.record_list, name='record_list'),
    path('categories/', views.manage_category, name='manage_category'),
    path('export/', views.export_csv, name='export_csv'),
    path('chart/', views.chart_view, name='chart'),
    path('categories/delete/', views.delete_category_ajax, name='delete_category_ajax')
]