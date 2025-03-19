from django.shortcuts import redirect

from .models import Post


class PostMixin:
    model = Post
    template_name = 'blog/create.html'


class DispatchMixin():
    def dispatch(self, request, *args, **kwargs):
        if self.get_object().author != request.user:
            return redirect(
                'blog:post_detail',
                post_id=self.kwargs['post_id']
            )
        return super().dispatch(request, *args, **kwargs)
