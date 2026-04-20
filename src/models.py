
import datetime

from sqlalchemy import DateTime, ForeignKey, Index, UniqueConstraint, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    ...

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True, index=True)
    username: Mapped[str | None] = mapped_column(server_default=None)
    password: Mapped[str]
    is_active: Mapped[bool] = mapped_column(server_default=text('True'))
    is_verified: Mapped[bool] = mapped_column(server_default=text('False'))
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    urls: Mapped[list['Urls']] = relationship(back_populates='user')


class Urls(Base):
    __tablename__ = 'urls'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='cascade'))
    url: Mapped[str] = mapped_column(index=True, unique=True) 
    clicks: Mapped[int] = mapped_column(server_default=text('0'))
    # custom_domain_name: Mapped[str |  None]
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    user: Mapped['User'] = relationship(back_populates='urls')
    __table_args__ = (
        UniqueConstraint('user_id', 'url', name='user_id_url_constraint'),
    )