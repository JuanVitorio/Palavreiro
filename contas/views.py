from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import redirect, render


def cadastro(request):
    if request.user.is_authenticated:
        return redirect('lista_palavras')
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        usuario = form.save()
        login(request, usuario)
        messages.success(request, 'Conta criada com sucesso. Bem-vindo ao Palavreiro!')
        return redirect('lista_palavras')
    return render(request, 'registration/cadastro.html', {'form': form})
