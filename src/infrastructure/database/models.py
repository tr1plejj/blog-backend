from sqlalchemy import BigInteger, String, Text, ForeignKey, Boolean
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Post(Base):
    __tablename__ = "post"
    __table_args__ = {"comment": "Посты"}

    slug: Mapped[str] = mapped_column(
        String(64), primary_key=True, comment="Уникальный идентификатор поста"
    )
    title: Mapped[str] = mapped_column(
        String(64), nullable=False, comment="Заголовок поста"
    )
    description: Mapped[str] = mapped_column(Text, nullable=False, comment="Тело поста")
    category_slug: Mapped[str] = mapped_column(
        ForeignKey("category.slug", ondelete="CASCADE"),
        comment="Идентификатор категории для поста",
    )


class Category(Base):
    __tablename__ = "category"
    __table_args__ = {"comment": "Категории постов"}

    slug: Mapped[str] = mapped_column(
        String(128), primary_key=True, comment="Уникальный идентификатор категории"
    )
    name: Mapped[str] = mapped_column(
        String(128), nullable=False, comment="Заголовок категории"
    )


class User(Base):
    __tablename__ = "user"
    __table_args__ = {"comment": "Пользователи"}

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, comment="Уникальный идентификатор пользователя"
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, comment="Почта пользователя"
    )
    hashed_password: Mapped[str] = mapped_column(
        Text, nullable=False, comment="Зашифрованный пароль пользователя"
    )
    is_admin: Mapped[bool] = mapped_column(
        Boolean, default=False, comment="Флаг, ялвяется ли пользователь администратором"
    )


class RefreshToken(Base):
    __tablename__ = "refresh_token"
    __table_args__ = {"comment": "Рефреш токены пользователей"}

    id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, comment="Уникальный идентификатор записи"
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("user.id"),
        unique=True,
        nullable=False,
        comment="Идентификатор пользователя",
    )
    refresh_token: Mapped[str] = mapped_column(
        Text, unique=True, nullable=False, comment="Рефреш токен пользователя"
    )
