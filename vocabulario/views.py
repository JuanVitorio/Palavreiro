from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .models import Palavra


@login_required
def lista_palavras(request):
    palavras = Palavra.objects.filter(usuario=request.user).select_related('idioma')
    return render(request, 'vocabulario/lista.html', {'palavras': palavras})
