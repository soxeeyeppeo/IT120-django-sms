from django.urls import path

from . import views

# No app_name: the shared rules use plain names "send" and "history".
urlpatterns = [
    path('', views.send, name='send'),
    path('history/', views.history, name='history'),
]
