from django.contrib import admin

from .models import Idioma, Palavra


@admin.register(Idioma)
class IdiomaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'usuario')
    list_filter = ('usuario',)
    search_fields = ('nome',)


@admin.register(Palavra)
class PalavraAdmin(admin.ModelAdmin):
    list_display = ('termo', 'traducao', 'idioma', 'usuario', 'criada_em')
    list_filter = ('idioma', 'usuario')
    search_fields = ('termo', 'traducao')
