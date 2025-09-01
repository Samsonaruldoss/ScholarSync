"""
URL configuration for main_studyplan project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from sub_studyplan import views
urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.login),
    path('sinup/',views.sinup,name="sinup"),
    path('search/', views.flash_prompt, name='flash_prompt'),
    path('planshow/', views.planshow, name='planshow'),
    path('add/', views.add_to_dashboard, name='add_to_dashboard'),
    path('remove/',views.remove_from_dashboard, name="remove_from_dashboard"),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('questions/', views.show_questions, name='show_questions'),
    path('submit-quiz/', views.submit_quiz, name='submit_quiz'),


]
