from src.uow import AbstractUnitOfWork


class PostService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow = uow
