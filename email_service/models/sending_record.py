"""
发送记录模型
"""
import enum
from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.orm import relationship
from email_service.models.base import Base, UUIDMixin


class SendingStatus(str, enum.Enum):
    """发送状态"""
    PENDING = "pending"  # 等待发送
    SENT = "sent"  # 已发送
    DELIVERED = "delivered"  # 已投递
    BOUNCED = "bounced"  # 退信
    FAILED = "failed"  # 失败


class SendingRecord(Base, UUIDMixin):
    """发送记录"""
    __tablename__ = "sending_records"
    
    email_id = Column(UUID(as_uuid=True), ForeignKey("email_messages.id", ondelete="CASCADE"), nullable=False, comment="邮件ID")
    provider_name = Column(String(100), nullable=False, comment="提供商名称")
    provider_message_id = Column(String(255), nullable=True, comment="提供商消息ID")
    status = Column(
        ENUM(SendingStatus, name="sending_status_enum", create_type=False),
        nullable=False,
        default=SendingStatus.PENDING,
        index=True,
        comment="发送状态"
    )
    error_message = Column(Text, nullable=True, comment="错误信息")
    retry_count = Column(Integer, default=0, nullable=False, comment="重试次数")
    max_retries = Column(Integer, default=3, nullable=False, comment="最大重试次数")
    sent_at = Column(DateTime, nullable=True, comment="发送时间")
    delivered_at = Column(DateTime, nullable=True, comment="投递时间")
    bounced_at = Column(DateTime, nullable=True, comment="退信时间")
    
    # 关系
    email = relationship("EmailMessage", back_populates="sending_records")
    tracking_events = relationship("TrackingEvent", back_populates="record", cascade="all, delete-orphan")
    tracking_links = relationship("TrackingLink", back_populates="record", cascade="all, delete-orphan")
    
    # 索引和约束
    __table_args__ = (
        Index("idx_sending_status", "status"),
        Index("idx_sending_email_status", "email_id", "status"),
        UniqueConstraint("email_id", "provider_name", name="uq_email_provider"),
    )
    
    def __repr__(self):
        return f"<SendingRecord(id={self.id}, email_id={self.email_id}, status='{self.status}')>"
