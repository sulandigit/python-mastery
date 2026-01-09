"""
追踪相关模型
"""
import enum
from datetime import datetime, timedelta
from sqlalchemy import Column, String, DateTime, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.orm import relationship
from email_service.models.base import Base, UUIDMixin


class TrackingEventType(str, enum.Enum):
    """追踪事件类型"""
    OPEN = "open"  # 打开
    CLICK = "click"  # 点击
    BOUNCE = "bounce"  # 退信
    SPAM_COMPLAINT = "spam_complaint"  # 垃圾邮件投诉


class TrackingEvent(Base, UUIDMixin):
    """追踪事件"""
    __tablename__ = "tracking_events"
    
    record_id = Column(UUID(as_uuid=True), ForeignKey("sending_records.id", ondelete="CASCADE"), nullable=False, comment="发送记录ID")
    event_type = Column(
        ENUM(TrackingEventType, name="tracking_event_type_enum", create_type=False),
        nullable=False,
        comment="事件类型"
    )
    ip_address = Column(String(50), nullable=True, comment="IP 地址")
    user_agent = Column(String(500), nullable=True, comment="User-Agent")
    country = Column(String(100), nullable=True, comment="国家")
    link_url = Column(String(2000), nullable=True, comment="点击链接 URL")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="创建时间")
    
    # 关系
    record = relationship("SendingRecord", back_populates="tracking_events")
    
    # 索引
    __table_args__ = (
        Index("idx_tracking_record_event", "record_id", "event_type"),
        Index("idx_tracking_created_at", "created_at"),
    )
    
    def __repr__(self):
        return f"<TrackingEvent(id={self.id}, record_id={self.record_id}, type='{self.event_type}')>"


class TrackingLink(Base, UUIDMixin):
    """短链接映射"""
    __tablename__ = "tracking_links"
    
    short_code = Column(String(20), unique=True, nullable=False, index=True, comment="短码")
    original_url = Column(String(2000), nullable=False, comment="原始 URL")
    record_id = Column(UUID(as_uuid=True), ForeignKey("sending_records.id", ondelete="CASCADE"), nullable=False, comment="发送记录ID")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="创建时间")
    expires_at = Column(DateTime, nullable=False, comment="过期时间")
    
    # 关系
    record = relationship("SendingRecord", back_populates="tracking_links")
    
    # 索引
    __table_args__ = (
        Index("idx_tracking_link_code", "short_code"),
        Index("idx_tracking_link_record", "record_id"),
    )
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.expires_at:
            # 默认 90 天过期
            self.expires_at = datetime.utcnow() + timedelta(days=90)
    
    @property
    def is_expired(self) -> bool:
        """是否已过期"""
        return datetime.utcnow() > self.expires_at
    
    def __repr__(self):
        return f"<TrackingLink(short_code='{self.short_code}', record_id={self.record_id})>"
