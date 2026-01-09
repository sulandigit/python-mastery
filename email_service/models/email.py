"""
邮件消息模型
"""
import enum
from sqlalchemy import Column, String, Text, Integer, DateTime, ForeignKey, ARRAY, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB, ENUM
from sqlalchemy.orm import relationship
from email_service.models.base import Base, UUIDMixin, TimestampMixin


class EmailStatus(str, enum.Enum):
    """邮件状态"""
    DRAFT = "draft"  # 草稿
    QUEUED = "queued"  # 已入队
    SENT = "sent"  # 已发送
    FAILED = "failed"  # 发送失败


class EmailMessage(Base, UUIDMixin, TimestampMixin):
    """邮件消息"""
    __tablename__ = "email_messages"
    
    template_id = Column(UUID(as_uuid=True), ForeignKey("email_templates.id"), nullable=True, comment="模板ID")
    recipient_email = Column(String(255), nullable=False, index=True, comment="收件人")
    cc = Column(ARRAY(String), nullable=True, comment="抄送")
    bcc = Column(ARRAY(String), nullable=True, comment="密送")
    subject = Column(String(500), nullable=False, comment="邮件主题")
    html_body = Column(Text, nullable=False, comment="HTML 邮件体")
    text_body = Column(Text, nullable=True, comment="纯文本邮件体")
    status = Column(
        ENUM(EmailStatus, name="email_status_enum", create_type=False), 
        nullable=False, 
        default=EmailStatus.DRAFT, 
        index=True,
        comment="邮件状态"
    )
    priority = Column(Integer, default=5, nullable=False, comment="优先级（1-10）")
    scheduled_at = Column(DateTime, nullable=True, index=True, comment="定时发送时间")
    metadata = Column(JSONB, nullable=True, default=dict, comment="额外元数据")
    
    # 关系
    template = relationship("EmailTemplate", back_populates="emails")
    sending_records = relationship("SendingRecord", back_populates="email", cascade="all, delete-orphan")
    
    # 索引
    __table_args__ = (
        Index("idx_email_status_created", "status", "created_at"),
        Index("idx_email_recipient", "recipient_email"),
    )
    
    def __repr__(self):
        return f"<EmailMessage(id={self.id}, recipient='{self.recipient_email}', status='{self.status}')>"
