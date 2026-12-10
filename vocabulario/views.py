from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import PalavraForm
from .models import Idioma, Palavra


def _palavra_do_usuario(request, pk):
    """Só devolve a palavra se ela pertencer ao usuário logado; senão, 404."""
    return get_object_or_404(Palavra, pk=pk, usuario=request.user)


@login_required
def lista_palavras(request):
    palavras = Palavra.objects.filter(usuario=request.user).select_related('idioma')
    idiomas = Idioma.objects.filter(usuario=request.user)

    busca = request.GET.get('q', '').strip()
    if busca:
        palavras = palavras.filter(Q(termo__icontains=busca) | Q(traducao__icontains=busca))

    idioma_id = request.GET.get('idioma', '')
    if idioma_id.isdigit():
        # Idioma de outro usuário não está em `idiomas`, então não filtra nada vazado.
        palavras = palavras.filter(idioma__in=idiomas.filter(pk=idioma_id))
    else:
        idioma_id = ''

    return render(request, 'vocabulario/lista.html', {
        'palavras': palavras,
        'idiomas': idiomas,
        'busca': busca,
        'idioma_id': idioma_id,
    })


@login_required
@require_http_methods(['GET', 'POST'])
def nova_palavra(request):
    form = PalavraForm(request.POST or None, usuario=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Palavra adicionada.')
        return redirect('lista_palavras')
    return render(request, 'vocabulario/formulario.html', {'form': form, 'titulo': 'Nova palavra'})


@login_required
@require_http_methods(['GET', 'POST'])
def editar_palavra(request, pk):
    palavra = _palavra_do_usuario(request, pk)
    form = PalavraForm(request.POST or None, instance=palavra, usuario=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Palavra atualizada.')
        return redirect('lista_palavras')
    return render(request, 'vocabulario/formulario.html', {'form': form, 'titulo': 'Editar palavra'})


@login_required
@require_http_methods(['GET', 'POST'])
def excluir_palavra(request, pk):
    palavra = _palavra_do_usuario(request, pk)
    if request.method == 'POST':
        palavra.delete()
        messages.success(request, 'Palavra excluída.')
        return redirect('lista_palavras')
    return render(request, 'vocabulario/confirmar_exclusao.html', {'palavra': palavra})
