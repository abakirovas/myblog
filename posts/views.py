from django.shortcuts import render, get_object_or_404, redirect
from .models import Post, Comment, Category
from .forms import CommentForm, RegisterForm
from django.contrib.auth import login, logout
from django.utils.dateparse import parse_date
from django.contrib import messages
from django.views.decorators.cache import never_cache
from django.core.mail import send_mail
from django.conf import settings

# --- Главная страница ---
def index(request):
    posts = Post.objects.filter(published=True).order_by('-created_at')
    categories = Category.objects.all()

    query = request.GET.get('q')
    category_slug = request.GET.get('category')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')

    if query:
        posts = posts.filter(title__icontains=query)
    if category_slug:
        posts = posts.filter(category__slug=category_slug)
    if date_from:
        posts = posts.filter(created_at__date__gte=parse_date(date_from))
    if date_to:
        posts = posts.filter(created_at__date__lte=parse_date(date_to))

    context = {
        'posts': posts,
        'categories': categories,
        'query': query,
        'selected_category': category_slug,
        'date_from': date_from,
        'date_to': date_to,
    }
    return render(request, 'posts/index.html', context)

# --- Регистрация пользователя ---
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Вы успешно зарегистрированы, {user.username}!")
            return redirect('index')
        else:
            messages.error(request, "Ошибка регистрации. Проверьте данные формы.")
    else:
        form = RegisterForm()
    return render(request, 'posts/register.html', {'form': form})

# --- Выход из аккаунта ---
def logout_view(request):
    logout(request)
    return redirect('index')

# --- Просмотр поста и добавление комментариев ---
@never_cache
def post_detail(request, slug):
    post = get_object_or_404(Post, slug=slug, published=True)
    comments = post.comments.filter(published=True).order_by('-created_at')

    # Флаг, можно ли удалить комментарий
    for comment in comments:
        comment.can_delete = request.user == comment.user or request.user.is_staff

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "Вы должны быть авторизованы, чтобы оставлять комментарии.")
            return redirect('login')

        form = CommentForm(request.POST)
        if form.is_valid():
            new_comment = form.save(commit=False)
            new_comment.post = post
            new_comment.user = request.user
            new_comment.save()
            messages.success(request, "Комментарий успешно добавлен!")

            # --- Отправка уведомления на почту ---
            subject = f"Новый комментарий на вашем сайте: {post.title}"
            message = f"Пользователь {request.user.username} оставил комментарий:\n\n{new_comment.content}\n\nСсылка на пост: http://127.0.0.1:8000/post/{post.slug}/"
            recipient_list = ['abakirovas980@gmail.com']
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                recipient_list,
                fail_silently=False,
            )

            return redirect('post_detail', slug=post.slug)
        else:
            messages.error(request, "Ошибка при добавлении комментария. Проверьте форму.")
    else:
        form = CommentForm()

    context = {
        'post': post,
        'comments': comments,
        'form': form,
    }
    return render(request, 'posts/post_detail.html', context)

# --- Удаление комментария ---
def delete_comment(request, comment_id):
    comment = get_object_or_404(Comment, id=comment_id)
    post_slug = comment.post.slug

    if request.user == comment.user or request.user.is_staff:
        comment.delete()
        messages.success(request, "Комментарий удалён.")
    else:
        messages.error(request, "Вы не можете удалять этот комментарий.")

    return redirect('post_detail', slug=post_slug)
