
import datetime

from pydantic import HttpUrl
from sqlalchemy import DateTime, ForeignKey, Index, String, UniqueConstraint, func, inspect, text
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(AsyncAttrs, DeclarativeBase):
    # model_config = ConfigDict(from_attributes=True)

    def to_dict(self):
        # Dynamically converts all mapped table columns to a dictionary
        return {c.key: getattr(self, c.key) for c in inspect(self).mapper.column_attrs}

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
    original_url: Mapped[str] = mapped_column(index=True)
    short_url: Mapped[str | None]
    short_code: Mapped[str | None] = mapped_column(String(10), unique=True, index=True)
    clicks: Mapped[int] = mapped_column(server_default=text('0'))
    # custom_domain_name: Mapped[str |  None]
    expires_at: Mapped[datetime.datetime | None] = mapped_column(server_default=None)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    user: Mapped['User'] = relationship(back_populates='urls')
    __table_args__ = (
        UniqueConstraint('user_id', 'original_url', name='user_id_original_url_constraint'),
    )
    
class UrlClicks(Base):
    __tablename__ = 'url_clicks'
    id: Mapped[int] = mapped_column(primary_key=True)
    url_id: Mapped[int] = mapped_column(ForeignKey('urls.id', ondelete='cascade'))
    short_code: Mapped[str]
    referer: Mapped[str | None]
    visitor_id: Mapped[str]
    os_name: Mapped[str]
    browser_name: Mapped[str]
    ip_address: Mapped[str]
    is_new_visitor: Mapped[bool]
    #os: Mapped[str]
    clicked_at: Mapped[datetime.datetime] = mapped_column(server_default=func.now())
