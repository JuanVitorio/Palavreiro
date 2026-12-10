from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AutenticacaoTests(TestCase):
    def test_cadastro_cria_usuario_e_faz_login(self):
        resposta = self.client.post(reverse('cadastro'), {
            'username': 'ana', 'password1': 'senha-forte-123', 'password2': 'senha-forte-123',
        })
        self.assertRedirects(resposta, reverse('lista_palavras'))
        self.assertTrue(User.objects.filter(username='ana').exists())
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_e_logout(self):
        User.objects.create_user('ana', password='senha-forte-123')
        resposta = self.client.post(reverse('login'), {'username': 'ana', 'password': 'senha-forte-123'})
        self.assertRedirects(resposta, reverse('lista_palavras'))
        self.client.post(reverse('logout'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_lista_exige_login(self):
        resposta = self.client.get(reverse('lista_palavras'))
        self.assertRedirects(resposta, f"{reverse('login')}?next={reverse('lista_palavras')}")
