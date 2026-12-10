from django.urls import path

from . import views

urlpatterns = [
    path('', views.lista_palavras, name='lista_palavras'),
    path('palavras/nova/', views.nova_palavra, name='nova_palavra'),
    path('palavras/<int:pk>/editar/', views.editar_palavra, name='editar_palavra'),
    path('palavras/<int:pk>/excluir/', views.excluir_palavra, name='excluir_palavra'),
    path('idiomas/', views.lista_idiomas, name='lista_idiomas'),
    path('idiomas/<int:pk>/editar/', views.editar_idioma, name='editar_idioma'),
    path('idiomas/<int:pk>/excluir/', views.excluir_idioma, name='excluir_idioma'),
]
