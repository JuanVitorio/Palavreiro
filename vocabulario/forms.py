from django import forms

from .models import Idioma, Palavra


class PalavraForm(forms.ModelForm):
    """Formulário de palavra. O idioma é digitado e criado para o usuário se ainda não existir."""

    idioma_nome = forms.CharField(
        label='Idioma', max_length=50,
        help_text='Ex.: Espanhol, Inglês. Se for novo, será criado automaticamente.',
    )

    class Meta:
        model = Palavra
        fields = ['termo', 'traducao', 'frase_exemplo']
        widgets = {'frase_exemplo': forms.Textarea(attrs={'rows': 3})}

    def __init__(self, *args, usuario, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuario = usuario
        self.order_fields(['idioma_nome', 'termo', 'traducao', 'frase_exemplo'])
        self.fields['idioma_nome'].widget.attrs['list'] = 'idiomas-do-usuario'
        self.nomes_idiomas = list(usuario.idiomas.values_list('nome', flat=True))
        if self.instance.pk:
            self.fields['idioma_nome'].initial = self.instance.idioma.nome

    def clean_idioma_nome(self):
        return ' '.join(self.cleaned_data['idioma_nome'].split())

    def save(self, commit=True):
        nome = self.cleaned_data['idioma_nome']
        idioma = Idioma.objects.filter(usuario=self.usuario, nome__iexact=nome).first()
        if idioma is None:
            idioma = Idioma.objects.create(usuario=self.usuario, nome=nome)
        palavra = super().save(commit=False)
        palavra.usuario = self.usuario
        palavra.idioma = idioma
        if commit:
            palavra.save()
        return palavra
