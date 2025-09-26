from src.uow import AbstractUnitOfWork


class CategoryService:
    def __init__(self, uow: AbstractUnitOfWork):
        self.uow = uow
