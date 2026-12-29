import mimetypes
import os
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage
from django.db import OperationalError, ProgrammingError


def _normalize_storage_name(name):
    return (name or '').replace('\\', '/').lstrip('/')


def _get_stored_media_model():
    from django.apps import apps
    return apps.get_model('core', 'StoredMediaFile')


class HybridMediaStorage(FileSystemStorage):
    """
    Media storage that writes to local MEDIA_ROOT and mirrors files into
    StoredMediaFile in the database so uploaded images/files persist across
    ephemeral or multi-container serverless deployments (e.g. Vercel /tmp).
    """

    def _repo_media_path(self, norm_name):
        if not norm_name:
            return None
        repo_media = Path(settings.BASE_DIR) / 'media'
        if Path(self.location).resolve() == repo_media.resolve():
            return None
        candidate = (repo_media / norm_name).resolve()
        try:
            candidate.relative_to(repo_media.resolve())
        except ValueError:
            return None
        return candidate

    def exists(self, name):
        norm = _normalize_storage_name(name)
        if not norm:
            return False
        try:
            if super().exists(norm):
                return True
        except Exception:
            pass

        repo_path = self._repo_media_path(norm)
        if repo_path and repo_path.is_file():
            return True

        try:
            StoredMediaFile = _get_stored_media_model()
            return StoredMediaFile.objects.filter(name=norm).exists()
        except (OperationalError, ProgrammingError, LookupError):
            return False

    def _save(self, name, content):
        norm = _normalize_storage_name(name)
        if hasattr(content, 'seek'):
            try:
                content.seek(0)
            except Exception:
                pass
        raw_bytes = content.read()
        if isinstance(raw_bytes, str):
            raw_bytes = raw_bytes.encode('utf-8')

        saved_name = norm
        try:
            saved_name = super()._save(norm, ContentFile(raw_bytes))
            saved_name = _normalize_storage_name(saved_name)
        except OSError:
            pass

        content_type = (
            getattr(content, 'content_type', '')
            or mimetypes.guess_type(saved_name)[0]
            or 'application/octet-stream'
        )
        try:
            StoredMediaFile = _get_stored_media_model()
            StoredMediaFile.objects.update_or_create(
                name=saved_name,
                defaults={
                    'content_type': content_type[:120],
                    'size': len(raw_bytes),
                    'data': raw_bytes,
                },
            )
        except (OperationalError, ProgrammingError, LookupError):
            pass

        return saved_name

    def _open(self, name, mode='rb'):
        norm = _normalize_storage_name(name)
        try:
            if super().exists(norm):
                return super()._open(norm, mode)
        except Exception:
            pass

        repo_path = self._repo_media_path(norm)
        if repo_path and repo_path.is_file():
            return open(repo_path, mode)

        try:
            StoredMediaFile = _get_stored_media_model()
            record = StoredMediaFile.objects.filter(name=norm).first()
            if record is not None:
                data = bytes(record.data)
                try:
                    super()._save(norm, ContentFile(data))
                except Exception:
                    pass
                return ContentFile(data, name=norm)
        except (OperationalError, ProgrammingError, LookupError):
            pass

        raise FileNotFoundError(f"Media file not found: {name}")

    def delete(self, name):
        norm = _normalize_storage_name(name)
        if not norm:
            return
        try:
            super().delete(norm)
        except Exception:
            pass
        try:
            StoredMediaFile = _get_stored_media_model()
            StoredMediaFile.objects.filter(name=norm).delete()
        except (OperationalError, ProgrammingError, LookupError):
            pass

    def size(self, name):
        norm = _normalize_storage_name(name)
        try:
            if super().exists(norm):
                return super().size(norm)
        except Exception:
            pass

        repo_path = self._repo_media_path(norm)
        if repo_path and repo_path.is_file():
            return os.path.getsize(repo_path)

        try:
            StoredMediaFile = _get_stored_media_model()
            size_val = StoredMediaFile.objects.filter(name=norm).values_list('size', flat=True).first()
            if size_val is not None:
                return size_val
        except (OperationalError, ProgrammingError, LookupError):
            pass

        raise FileNotFoundError(f"Media file not found: {name}")
