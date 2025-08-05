import uuid
from datetime import datetime
from decimal import Decimal
from typing import Annotated
from sqlalchemy import UniqueConstraint, func, TIMESTAMP, Integer, inspect
from sqlalchemy.orm import Mapped, mapped_column, relationship, DeclarativeBase, declared_attr
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine, AsyncSession
from app.config import database_url
from app.dao.database import Base, str_uniq
from sqlalchemy import ForeignKey, Text, String
from app.auth.models import User


class Blog(Base):
    # Заголовок статьи
    title: Mapped[str_uniq]

    # Автор (внешний ключ на таблицу Users)
    author: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    
    # Содержание статьи в формате Markdown
    content: Mapped[str] = mapped_column(Text)

    short_description: Mapped[str] = mapped_column(Text)

    # Статус статьи
    status: Mapped[str] = mapped_column(default="published", server_default='published')

    # Ссылка на объект пользователя
    user: Mapped["User"] = relationship("User", back_populates="blogs")

    blogs: Mapped[list["Blog"]] = relationship(
    back_populates="user"  # Должно совпадать с именем в модели Blogs
    )

    # Связь с тегами через промежуточную таблицу
    tags: Mapped[list["Tag"]] = relationship(
        secondary="blog_tags",  # Указываем промежуточную таблицу
        back_populates="blogs"
    )


class Tag(Base):
    # Название тега
    name: Mapped[str] = mapped_column(String(50), unique=True)

    # Обратная связь с блогами
    blogs: Mapped[list["Blog"]] = relationship(
        secondary="blog_tags",
        back_populates="tags"
    )

class BlogTag(Base):
    # Внешние ключи для связи блогов и тегов
    blog_id: Mapped[int] = mapped_column(ForeignKey("blogs.id", ondelete="CASCADE"), nullable=False)
    tag_id: Mapped[int] = mapped_column(ForeignKey("tags.id", ondelete="CASCADE"), nullable=False)
    
    # Уникальное ограничение для предотвращения дублирования
    __table_args__ = (
        UniqueConstraint('blog_id', 'tag_id', name='uq_blog_tag'),
    )