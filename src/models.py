
import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String, UniqueConstraint, func, inspect, text
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(AsyncAttrs, DeclarativeBase):
    # model_config = ConfigDict(from_attributes=True)

    def to_dict(self):
        # Dynamically converts all mapped table columns to a dictionary
        return {c.key: getattr(self, c.key) for c in inspect(self).mapper.column_attrs}



class Urls(Base):
    __tablename__ = 'urls'
    id: Mapped[int] = mapped_column(primary_key=True)
    original_url: Mapped[str] = mapped_column(index=True)
    short_url: Mapped[str | None]
    short_code: Mapped[str | None] = mapped_column(String(10), unique=True, index=True)
    clicks: Mapped[int] = mapped_column(server_default=text('0'))
    # custom_domain_name: Mapped[str |  None]
    expires_at: Mapped[datetime.datetime | None] = mapped_column(server_default=None)
    created_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    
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
