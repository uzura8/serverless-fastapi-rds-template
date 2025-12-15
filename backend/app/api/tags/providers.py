# app/api/tags/providers.py

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories.tag import TagRepository
from .use_case import ListTags, GetTag, CreateTag, UpdateTag, DeleteTag


def get_tag_repository(
    session: AsyncSession = Depends(get_session),
) -> TagRepository:
    return TagRepository(session)


def get_list_tags_use_case(
    session: AsyncSession = Depends(get_session),
    repo: TagRepository = Depends(
        get_tag_repository),
) -> ListTags:
    return ListTags(session, repo)


def get_get_tag_use_case(
    session: AsyncSession = Depends(get_session),
    repo: TagRepository = Depends(get_tag_repository),
) -> GetTag:
    """GET /tags/{id} 用 use case provider"""
    return GetTag(session, repo)


def get_create_tag_use_case(
    session: AsyncSession = Depends(get_session),
    repo: TagRepository = Depends(get_tag_repository),
) -> CreateTag:
    """POST /tags 用 use case provider"""
    return CreateTag(session, repo)


def get_update_tag_use_case(
    session: AsyncSession = Depends(get_session),
    repo: TagRepository = Depends(get_tag_repository),
) -> UpdateTag:
    """PUT /tags/{id} 用 use case provider"""
    return UpdateTag(session, repo)


def get_delete_tag_use_case(
    session: AsyncSession = Depends(get_session),
    repo: TagRepository = Depends(get_tag_repository),
) -> DeleteTag:
    """DELETE /tags/{id} 用 use case provider"""
    return DeleteTag(session, repo)
