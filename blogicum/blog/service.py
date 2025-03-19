from django.core.paginator import Paginator
from django.db.models import Count
from django.utils import timezone

from .constants import PAGINATE_COUNT
from .models import Post


def filter_posts(post_list, filter_flag=True):
    if filter_flag:
        post_list = post_list.filter(
            pub_date__lte=timezone.now(),
            is_published=True,
            category__is_published=True,
        )
    return post_list.select_related('location', 'category', 'author').annotate(
        comment_count=Count('comments')
    ).order_by(Post._meta.ordering[0])


def paginate_posts(request, post_list, paginate_count=PAGINATE_COUNT):
    paginator = Paginator(post_list, paginate_count)
    page_number = request.GET.get('page')
    return paginator.get_page(page_number)
