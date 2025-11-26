from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from .models import Post, Category, Comment

class BlogTests(TestCase):

    def setUp(self):
        # Создаем тестового пользователя
        self.user = User.objects.create_user(username='testuser', password='12345')

        # Создаем категории
        self.category1 = Category.objects.create(name='Категория1')
        self.category2 = Category.objects.create(name='Категория2')

        # Создаем посты
        self.post1 = Post.objects.create(
            title='Пост 1',
            content='Содержание поста 1',
            category=self.category1,
            published=True
        )
        self.post2 = Post.objects.create(
            title='Пост 2',
            content='Содержание поста 2',
            category=self.category2,
            published=True
        )

        # Создаем комментарий
        self.comment = Comment.objects.create(
            post=self.post1,
            topic='Тема комментария',
            content='Текст комментария',
            user=self.user,
            published=True
        )

        # Клиент для тестов
        self.client = Client()

    # --- Главная страница ---
    def test_index_page(self):
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'posts/index.html')
        # Проверяем, что посты отображаются
        self.assertContains(response, self.post1.title)
        self.assertContains(response, self.post2.title)

    # --- Фильтры на главной странице ---
    def test_index_page_filters(self):
        # Поиск по заголовку
        response = self.client.get(reverse('index'), {'q': 'Пост 1'})
        self.assertContains(response, 'Пост 1')
        self.assertNotContains(response, 'Пост 2')

        # Фильтр по категории
        response = self.client.get(reverse('index'), {'category': self.category2.slug})
        self.assertContains(response, 'Пост 2')
        self.assertNotContains(response, 'Пост 1')

    # --- Регистрация пользователя ---
    def test_register_user(self):
        response = self.client.post(reverse('register'), {
            'username': 'newuser',
            'email': 'newuser@test.com',
            'password1': 'ComplexPass123',
            'password2': 'ComplexPass123'
        })
        self.assertEqual(response.status_code, 302)  # редирект после регистрации
        self.assertTrue(User.objects.filter(username='newuser').exists())

    # --- Логин и логаут ---
    def test_login_logout(self):
        login = self.client.login(username='testuser', password='12345')
        self.assertTrue(login)

        response = self.client.get(reverse('logout'))
        self.assertEqual(response.status_code, 302)

    # --- Просмотр поста ---
    def test_post_detail_view(self):
        response = self.client.get(reverse('post_detail', kwargs={'slug': self.post1.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post1.title)
        self.assertContains(response, self.comment.content)

    # --- Добавление комментария ---
    def test_add_comment_authenticated(self):
        self.client.login(username='testuser', password='12345')
        response = self.client.post(reverse('post_detail', kwargs={'slug': self.post1.slug}), {
            'topic': 'Новая тема',
            'content': 'Новый комментарий'
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Comment.objects.filter(topic='Новая тема').exists())

    def test_add_comment_unauthenticated(self):
        response = self.client.post(reverse('post_detail', kwargs={'slug': self.post1.slug}), {
            'topic': 'Новая тема',
            'content': 'Новый комментарий'
        })
        self.assertRedirects(response, reverse('login'))

    # --- Удаление комментария ---
    def test_delete_comment_by_author(self):
        self.client.login(username='testuser', password='12345')
        response = self.client.get(reverse('delete_comment', kwargs={'comment_id': self.comment.id}))
        self.assertRedirects(response, reverse('post_detail', kwargs={'slug': self.post1.slug}))
        self.assertFalse(Comment.objects.filter(id=self.comment.id).exists())

    def test_delete_comment_unauthorized(self):
        other_user = User.objects.create_user(username='other', password='pass123')
        self.client.login(username='other', password='pass123')
        response = self.client.get(reverse('delete_comment', kwargs={'comment_id': self.comment.id}))
        self.assertRedirects(response, reverse('post_detail', kwargs={'slug': self.post1.slug}))
        self.assertTrue(Comment.objects.filter(id=self.comment.id).exists())
