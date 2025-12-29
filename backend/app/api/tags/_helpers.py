# app/api/tags/_helpers.py
from app.core.errors import NotFound
from app.models import TagModel
from app.repositories import TagRepository


async def get_tag_or_404(repo: TagRepository, tag_id: int) -> TagModel:
    tag = await repo.get_one_by_pk(tag_id)
    if tag is None:
        raise NotFound("Tag not found")
    return tag
