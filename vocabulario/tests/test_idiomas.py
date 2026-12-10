from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from vocabulario.models import Idioma, Palavra

User = get_user_model()


class IdiomaTests(TestCase):
    def setUp(self):
        self.usuario = User.objects.create_user('ana', password='senha-forte-123')
        self.client.force_login(self.usuario)

    def test_cadastrar_e_editar(self):
        self.client.post(reverse('lista_idiomas'), {'nome': '  Francês '})
        idioma = Idioma.objects.get()
        self.assertEqual((idioma.nome, idioma.usuario), ('Francês', self.usuario))
        self.client.post(reverse('editar_idioma', args=[idioma.pk]), {'nome': 'Italiano'})
        idioma.refresh_from_db()
        self.assertEqual(idioma.nome, 'Italiano')

    def test_nao_aceita_repetido(self):
        Idioma.objects.create(usuario=self.usuario, nome='Inglês')
        resposta = self.client.post(reverse('lista_idiomas'), {'nome': 'inglês'})
        self.assertContains(resposta, 'Você já cadastrou esse idioma.')
        self.assertEqual(Idioma.objects.count(), 1)

    def test_outro_usuario_pode_ter_o_mesmo_nome(self):
        outro = User.objects.create_user('beto', password='senha-forte-123')
        Idioma.objects.create(usuario=outro, nome='Inglês')
        self.client.post(reverse('lista_idiomas'), {'nome': 'Inglês'})
        self.assertEqual(Idioma.objects.filter(usuario=self.usuario).count(), 1)

    def test_sem_idiomas_nao_cadastra_palavra(self):
        url = reverse('nova_palavra')
        self.assertContains(self.client.get(url), 'Não há idiomas cadastrados.')
        resposta = self.client.post(url, {'idioma': 1, 'termo': 'a', 'traducao': 'b'})
        self.assertContains(resposta, 'Não há idiomas cadastrados.')
        self.assertFalse(Palavra.objects.exists())

    def test_excluir_idioma_com_palavras_e_bloqueado(self):
        idioma = Idioma.objects.create(usuario=self.usuario, nome='Inglês')
        Palavra.objects.create(usuario=self.usuario, idioma=idioma, termo='a', traducao='b')
        resposta = self.client.post(reverse('excluir_idioma', args=[idioma.pk]), follow=True)
        self.assertContains(resposta, 'tem palavras cadastradas')
        self.assertTrue(Idioma.objects.exists())
        self.assertTrue(Palavra.objects.exists())

    def test_excluir_idioma_vazio(self):
        idioma = Idioma.objects.create(usuario=self.usuario, nome='Inglês')
        self.client.post(reverse('excluir_idioma', args=[idioma.pk]))
        self.assertFalse(Idioma.objects.exists())

    def test_excluir_usuario_continua_apagando_tudo(self):
        idioma = Idioma.objects.create(usuario=self.usuario, nome='Inglês')
        Palavra.objects.create(usuario=self.usuario, idioma=idioma, termo='a', traducao='b')
        self.usuario.delete()
        self.assertFalse(Idioma.objects.exists() or Palavra.objects.exists())
