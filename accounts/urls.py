from django.urls import path
from .views import SignUpView, ProfileEditView, ProfilePageView,ManagerDashBoardView
from django.contrib import admin
from . import views

app_name = 'accounts'

urlpatterns=[
    path('signup/', SignUpView.as_view(), name='signup'),
    path('edit_profile/<int:pk>/', ProfileEditView.as_view(), name = 'edit_profile'),
    path('profile/<int:pk>/', ProfilePageView.as_view(), name='show_profile'),
    path('manager_dashboard/', views.ManagerDashBoardView.as_view(), name='manager_dashboard'),
]