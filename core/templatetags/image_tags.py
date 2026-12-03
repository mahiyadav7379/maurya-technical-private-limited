import os
from functools import lru_cache
from django import template
from django.conf import settings
from PIL import Image

register = template.Library()


def _resolve_local_path(url_or_path):
    if not url_or_path or not isinstance(url_or_path, str):
        return None
    clean = url_or_path.split('?')[0].strip()
    if clean.startswith('/static/'):
        rel = clean[len('/static/'):]
        p = os.path.join(settings.BASE_DIR, 'static', rel.replace('/', os.sep))
        if os.path.exists(p):
            return p, clean
    elif clean.startswith('/media/'):
        rel = clean[len('/media/'):]
        p = os.path.join(settings.MEDIA_ROOT, rel.replace('/', os.sep))
        if os.path.exists(p):
            return p, clean
    return None


@lru_cache(maxsize=256)
def _get_image_meta(url_or_path):
    resolved = _resolve_local_path(url_or_path)
    if not resolved:
        return None
    local_path, clean_url = resolved
    try:
        with Image.open(local_path) as im:
            w, h = im.size
    except Exception:
        return None
    base_fs, ext = os.path.splitext(local_path)
    base_url, _ = os.path.splitext(clean_url)
    resp_fs = f"{base_fs}-480w.webp"
    has_480w = ext.lower() == '.webp' and os.path.exists(resp_fs)
    srcset = f"{base_url}-480w.webp 480w, {clean_url} {w}w" if has_480w else ""
    return {'width': w, 'height': h, 'srcset': srcset}


@register.filter
def img_width(url_or_path):
    meta = _get_image_meta(url_or_path)
    return meta['width'] if meta else ''


@register.filter
def img_height(url_or_path):
    meta = _get_image_meta(url_or_path)
    return meta['height'] if meta else ''


@register.filter
def webp_srcset(url_or_path):
    meta = _get_image_meta(url_or_path)
    return meta['srcset'] if meta else ''
