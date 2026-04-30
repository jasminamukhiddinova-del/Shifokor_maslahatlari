# doctor/urls.py
from django.urls import path
from django.views.generic import TemplateView
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('doctor/register/', views.register_view, name='register'),
    path('registration/login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout_view'), 
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),
    path('doctor/dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('patient/dashboard/', views.patient_dashboard, name='patient_dashboard'),

    path('chat/<int:user_id>/', views.chat_view, name='chat'),
    path('chat/<int:user_id>/messages/', views.chat_messages, name='chat_messages'),
    path('send-message/', views.send_message, name='send_message'),

    path('advice/', views.advice_list, name='advice_list'),
    path('advice/new/', views.advice_create, name='advice_create'),
    path('advice/<int:pk>/', views.advice_detail, name='advice_detail'),
    path('advice/patient/', views.advice_list_for_patients, name='patient_advice_list'),

    path('patients/', views.patient_list, name='patient_list'),
    path('doctors/', views.doctor_list, name='doctor_list'),
    path('articles/', views.article_list, name='article_list'),
    path('articles/new/', views.article_create, name='article_create'),
    path('patient/articles/', views.article_list_for_patients, name='patient_article_list'),
    path('articles/<int:pk>/', views.article_detail, name='article_detail'),
    path('comments/', views.comments_view, name='comments'),

    path('about/', TemplateView.as_view(template_name='doctor/about.html'), name='about'),
    path('contact/', TemplateView.as_view(template_name='doctor/contact.html'), name='contact'),
    path('privacy/', TemplateView.as_view(template_name='doctor/privacy.html'), name='privacy'),
]