from django.urls import include, path

from . import views

app_name = 'blog'

profile_urls = [
    path('edit/',
         views.profile_update_view,
         name='edit_profile'),
    path('<str:username>/',
         views.profile_view,
         name='profile'),
]

posts_urls = [
    path('<int:post_id>/',
         views.PostDetailView.as_view(),
         name='post_detail'),
    path('create/',
         views.PostCreateView.as_view(),
         name='create_post'),
    path('<int:post_id>/edit/',
         views.PostUpdateView.as_view(),
         name='edit_post'),
    path('<int:post_id>/delete/',
         views.PostDeleteView.as_view(),
         name='delete_post'),
    path('<int:post_id>/add_comment/',
         views.add_comment,
         name='add_comment'),
    path('<int:post_id>/edit_comment/<int:comment_id>/',
         views.edit_comment,
         name='edit_comment'),
    path('<int:post_id>/delete_comment/<int:comment_id>/',
         views.delete_comment,
         name='delete_comment'),
]

urlpatterns = [
    path('', views.index, name='index'),
    path('profile/', include(profile_urls)),
    path('category/<slug:category_slug>/',
         views.CategoryListView.as_view(),
         name='category_posts'),
    path('posts/', include(posts_urls))
]
