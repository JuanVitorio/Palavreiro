from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Idioma(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='idiomas'
    )
    nome = models.CharField('nome', max_length=50)

    class Meta:
        ordering = ['nome']
        verbose_name = 'idioma'
        verbose_name_plural = 'idiomas'
        constraints = [
            models.UniqueConstraint(
                fields=['usuario', 'nome'], name='idioma_unico_por_usuario'
            ),
        ]

    def __str__(self):
        return self.nome


class Palavra(models.Model):
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='palavras'
    )
    idioma = models.ForeignKey(
        Idioma, on_delete=models.RESTRICT, related_name='palavras', verbose_name='idioma'
    )
    termo = models.CharField('termo original', max_length=200)
    traducao = models.CharField('tradução', max_length=200)
    frase_exemplo = models.TextField('frase de exemplo', blank=True)
    criada_em = models.DateTimeField('criada em', auto_now_add=True)

    class Meta:
        ordering = ['-criada_em']
        verbose_name = 'palavra'
        verbose_name_plural = 'palavras'

    def __str__(self):
        return f'{self.termo} ({self.traducao})'

    def clean(self):
        # Vale também para o admin: o idioma tem que ser do mesmo dono da palavra.
        if self.idioma_id and self.usuario_id and self.idioma.usuario_id != self.usuario_id:
            raise ValidationError('O idioma escolhido não pertence a este usuário.')
