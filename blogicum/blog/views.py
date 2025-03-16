from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView
)

from .constants import PAGINATE_COUNT
from .forms import PostForm, ProfileForm, CommentForm
from .mixins import PostMixin, DispatchMixin
from .models import Post, Category, Comment, User
from .service import paginate_posts


def filter_posts(post_list, filter_flag=True):
    if filter_flag:
        post_list = post_list.filter(
            pub_date__lte=timezone.now(),
            is_published=True,
            category__is_published=True,
        )
    return post_list.prefetch_related('comments').annotate(
        comment_count=Count('comments')
    ).order_by(Post._meta.ordering[0])


def index(request):
    post_list = filter_posts(
        Post.objects.select_related('location', 'category', 'author')
    )
    page_obj = paginate_posts(request, post_list)
    context = {'page_obj': page_obj}
    return render(request, 'blog/index.html', context)


def profile_view(request, username):
    user = get_object_or_404(User, username=username)
    post_list = filter_posts(
        user.posts.select_related('location', 'category', 'author'),
        filter_flag=request.user.username != username
    )
    page_obj = paginate_posts(request, post_list)
    context = {
        'profile': user,
        'page_obj': page_obj,
    }
    return render(request, 'blog/profile.html', context)


@login_required
def profile_update_view(request):
    user = get_object_or_404(User, username=request.user.username)
    form = ProfileForm(request.POST or None, instance=user)
    if form.is_valid():
        form.save()
        return redirect(reverse('blog:profile', args=[user.username]))
    context = {'form': form}
    return render(request, 'blog/user.html', context)


class PostCreateView(LoginRequiredMixin, PostMixin, CreateView):
    form_class = PostForm

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)


class PostDetailView(DetailView):
    model = Post
    template_name = 'blog/detail.html'
    pk_url_kwarg = 'post_id'

    def get_object(self):
        post = get_object_or_404(Post, pk=self.kwargs[self.pk_url_kwarg])
        if self.request.user != post.author:
            post = get_object_or_404(
                filter_posts(Post.objects),
                pk=self.kwargs[self.pk_url_kwarg],
            )
        return post

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = CommentForm()
        context['comments'] = self.object.comments.select_related('author')
        return context


class PostUpdateView(DispatchMixin, PostMixin, UpdateView):
    form_class = PostForm
    pk_url_kwarg = 'post_id'


class PostDeleteView(DispatchMixin, PostMixin, DeleteView):
    pk_url_kwarg = 'post_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = PostForm(instance=self.object)
        return context

    def get_success_url(self):
        return reverse(
            'blog:profile',
            kwargs={'username': self.request.user}
        )


class CategoryListView(ListView):
    model = Post
    template_name = 'blog/category.html'
    paginate_by = PAGINATE_COUNT
    pk_url_kwarg = 'category_slug'

    def get_category(self):
        return get_object_or_404(
            Category,
            is_published=True,
            slug=self.kwargs[self.pk_url_kwarg]
        )

    def get_queryset(self):
        category = self.get_category()
        queryset = filter_posts(category.posts)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.get_category()
        return context


@login_required
def add_comment(request, post_id):
    post = get_object_or_404(Post, pk=post_id)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
    return redirect('blog:post_detail', post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    instance = get_object_or_404(Comment, id=comment_id)
    form = CommentForm(request.POST or None, instance=instance)
    if form.is_valid() and instance.author == request.user:
        form.save()
        return redirect('blog:post_detail', post_id)
    context = {
        'form': form,
        'comment': instance,
    }
    return render(request, 'blog/comment.html', context)


@login_required
def delete_comment(request, post_id, comment_id):
    instance = get_object_or_404(Comment, id=comment_id)
    if request.method == 'POST' and instance.author == request.user:
        instance.delete()
        return redirect('blog:post_detail', post_id)
    context = {'comment': instance}
    return render(request, 'blog/comment.html', context)
