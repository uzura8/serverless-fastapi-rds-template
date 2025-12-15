from app.schemas.tag import TagSchema, TagCreateSchema
from app.api.dependencies.pagination import CustomPage


class GetTagsResponse(CustomPage[TagSchema]):
    pass


class GetTagResponse(TagSchema):
    pass


class PostTagRequest(TagCreateSchema):
    pass


class PostTagResponse(TagSchema):
    pass


class PutTagRequest(TagCreateSchema):
    pass


class PutTagResponse(TagSchema):
    pass
