from django.urls import path
from . import views

app_name = 'main'

urlpatterns = [
    # Main page
    path('', views.index, name='index'),
    
    # API endpoints
    path('api/documents/', views.document_list, name='document_list'),
    path('api/documents/<int:pk>/', views.document_detail, name='document_detail'),
    path('api/search/', views.search, name='search'),
]
