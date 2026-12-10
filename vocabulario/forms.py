from django import forms

from .models import Idioma, Palavra


class IdiomaForm(forms.ModelForm):
    class Meta:
        model = Idioma
        fields = ['nome']

    def __init__(self, *args, usuario, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.usuario = usuario

    def clean_nome(self):
        nome = ' '.join(self.cleaned_data['nome'].split())
        repetidos = Idioma.objects.filter(usuario=self.instance.usuario, nome__iexact=nome)
        if repetidos.exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('Você já cadastrou esse idioma.')
        return nome


class PalavraForm(forms.ModelForm):
    """Formulário de palavra. Só aceita idiomas do próprio usuário."""

    class Meta:
        model = Palavra
        fields = ['idioma', 'termo', 'traducao', 'frase_exemplo']
        widgets = {'frase_exemplo': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, usuario, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.usuario = usuario
        # O queryset é a validação no backend: id de outro usuário é rejeitado.
        self.fields['idioma'].queryset = usuario.idiomas.all()
        self.fields['idioma'].empty_label = 'Selecione um idioma'
