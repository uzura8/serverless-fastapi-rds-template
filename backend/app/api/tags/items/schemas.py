from app.schemas.item_tag import ItemTagSchema, AttachItemToTagRequest


class PostItemTagRequest(AttachItemToTagRequest):
    pass


class PostItemTagResponse(ItemTagSchema):
    pass
