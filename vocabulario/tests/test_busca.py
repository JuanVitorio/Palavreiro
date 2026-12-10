from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from vocabulario.models import Idioma, Palavra

User = get_user_model()


class BuscaEFiltroTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = User.objects.create_user('ana', password='senha-forte-123')
        cls.beto = User.objects.create_user('beto', password='senha-forte-123')
        cls.es = Idioma.objects.create(usuario=cls.ana, nome='Espanhol')
        cls.en = Idioma.objects.create(usuario=cls.ana, nome='Inglês')
        cls.de_beto = Idioma.objects.create(usuario=cls.beto, nome='Alemão')
        Palavra.objects.create(usuario=cls.ana, idioma=cls.es, termo='perro', traducao='cachorro')
        Palavra.objects.create(usuario=cls.ana, idioma=cls.en, termo='dog', traducao='cão')
        Palavra.objects.create(usuario=cls.ana, idioma=cls.en, termo='house', traducao='casa')
        Palavra.objects.create(usuario=cls.beto, idioma=cls.de_beto, termo='Hund', traducao='cachorro')

    def setUp(self):
        self.client.force_login(self.ana)
        self.url = reverse('lista_palavras')

    def test_busca_no_termo(self):
        resposta = self.client.get(self.url, {'q': 'DOG'})
        self.assertEqual([p.termo for p in resposta.context['palavras']], ['dog'])

    def test_busca_na_traducao(self):
        resposta = self.client.get(self.url, {'q': 'cachorro'})
        self.assertEqual([p.termo for p in resposta.context['palavras']], ['perro'])  # não traz a de Beto

    def test_filtro_por_idioma(self):
        resposta = self.client.get(self.url, {'idioma': self.en.pk})
        self.assertEqual({p.termo for p in resposta.context['palavras']}, {'dog', 'house'})

    def test_busca_combinada_com_filtro(self):
        resposta = self.client.get(self.url, {'q': 'ca', 'idioma': self.en.pk})  # cão/casa/cachorro
        self.assertEqual([p.termo for p in resposta.context['palavras']], ['house'])
        resposta = self.client.get(self.url, {'q': 'dog', 'idioma': self.es.pk})
        self.assertEqual(list(resposta.context['palavras']), [])

    def test_filtro_lista_apenas_idiomas_do_usuario(self):
        resposta = self.client.get(self.url)
        self.assertEqual(set(resposta.context['idiomas']), {self.es, self.en})

    def test_filtro_com_idioma_de_outro_usuario_nao_vaza_nada(self):
        resposta = self.client.get(self.url, {'idioma': self.de_beto.pk})
        self.assertEqual(list(resposta.context['palavras']), [])

    def test_idioma_invalido_e_ignorado(self):
        resposta = self.client.get(self.url, {'idioma': 'abc'})
        self.assertEqual(len(resposta.context['palavras']), 3)
