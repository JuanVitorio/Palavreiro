"""Regra principal: um usuário não pode ver nem alterar as palavras de outro."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from vocabulario.models import Idioma, Palavra

User = get_user_model()


class IsolamentoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.ana = User.objects.create_user('ana', password='senha-forte-123')
        cls.beto = User.objects.create_user('beto', password='senha-forte-123')
        idioma_ana = Idioma.objects.create(usuario=cls.ana, nome='Espanhol')
        idioma_beto = Idioma.objects.create(usuario=cls.beto, nome='Alemão')
        cls.palavra_ana = Palavra.objects.create(
            usuario=cls.ana, idioma=idioma_ana, termo='gato', traducao='gato-ana')
        cls.palavra_beto = Palavra.objects.create(
            usuario=cls.beto, idioma=idioma_beto, termo='Haus', traducao='casa-beto')

    def setUp(self):
        self.client.force_login(self.ana)

    def test_lista_mostra_apenas_palavras_do_proprio_usuario(self):
        resposta = self.client.get(reverse('lista_palavras'))
        self.assertContains(resposta, 'gato-ana')
        self.assertNotContains(resposta, 'casa-beto')

    def test_nao_edita_palavra_de_outro_usuario(self):
        url = reverse('editar_palavra', args=[self.palavra_beto.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        resposta = self.client.post(url, {
            'idioma_nome': 'Alemão', 'termo': 'hackeado', 'traducao': 'x', 'frase_exemplo': ''})
        self.assertEqual(resposta.status_code, 404)
        self.palavra_beto.refresh_from_db()
        self.assertEqual(self.palavra_beto.termo, 'Haus')

    def test_nao_exclui_palavra_de_outro_usuario(self):
        url = reverse('excluir_palavra', args=[self.palavra_beto.pk])
        self.assertEqual(self.client.get(url).status_code, 404)
        self.assertEqual(self.client.post(url).status_code, 404)
        self.assertTrue(Palavra.objects.filter(pk=self.palavra_beto.pk).exists())

    def test_anonimo_e_redirecionado_ao_login(self):
        self.client.logout()
        for nome, args in [('lista_palavras', []), ('nova_palavra', []),
                           ('editar_palavra', [self.palavra_ana.pk]),
                           ('excluir_palavra', [self.palavra_ana.pk])]:
            resposta = self.client.get(reverse(nome, args=args))
            self.assertEqual(resposta.status_code, 302, nome)
            self.assertTrue(resposta.url.startswith(reverse('login')), nome)

    def test_nova_palavra_nao_reaproveita_idioma_de_outro_usuario(self):
        self.client.post(reverse('nova_palavra'), {
            'idioma_nome': 'alemão', 'termo': 'Tisch', 'traducao': 'mesa', 'frase_exemplo': ''})
        nova = Palavra.objects.get(termo='Tisch')
        self.assertEqual(nova.usuario, self.ana)
        self.assertEqual(nova.idioma.usuario, self.ana)
        self.assertNotEqual(nova.idioma.pk, Idioma.objects.get(usuario=self.beto).pk)


class CrudTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user('ana', password='senha-forte-123')
        self.client.force_login(self.usuario)

    def test_criar_editar_e_excluir(self):
        self.client.post(reverse('nova_palavra'), {
            'idioma_nome': 'Inglês', 'termo': 'book', 'traducao': 'livro', 'frase_exemplo': 'A book.'})
        palavra = Palavra.objects.get()
        self.assertEqual(palavra.idioma.nome, 'Inglês')

        self.client.post(reverse('editar_palavra', args=[palavra.pk]), {
            'idioma_nome': 'inglês', 'termo': 'books', 'traducao': 'livros', 'frase_exemplo': ''})
        palavra.refresh_from_db()
        self.assertEqual(palavra.termo, 'books')
        self.assertEqual(Idioma.objects.count(), 1)  # reaproveitou o idioma, sem duplicar

        self.client.post(reverse('excluir_palavra', args=[palavra.pk]))
        self.assertFalse(Palavra.objects.exists())
