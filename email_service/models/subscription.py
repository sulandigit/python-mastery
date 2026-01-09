"""
订阅管理模型
"""
import enum
import uuid
from sqlalchemy import Column, String, Boolean, DateTime, Index, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, ENUM
from email_service.models.base import Base, UUIDMixin, TimestampMixin


class SubscriptionType(str, enum.Enum):
    """订阅类型"""
    NEWSLETTER = "newsletter"  # 新闻通讯
    MARKETING = "marketing"  # 营销邮件
    ALL = "all"  # 所有类型


class Subscription(Base, UUIDMixin, TimestampMixin):
    """订阅管理"""
    __tablename__ = "subscriptions"
    
    email = Column(String(255), nullable=False, index=True, comment="邮箱地址")
    is_subscribed = Column(Boolean, default=True, nullable=False, comment="是否订阅")
    unsubscribe_token = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, nullable=False, index=True, comment="退订令牌")
    subscription_type = Column(
        ENUM(SubscriptionType, name="subscription_type_enum", create_type=False),
        nullable=False,
        default=SubscriptionType.ALL,
        comment="订阅类型"
    )
    unsubscribed_at = Column(DateTime, nullable=True, comment="退订时间")
    
    # 索引和约束
    __table_args__ = (
        UniqueConstraint("email", "subscription_type", name="uq_email_subscription_type"),
        Index("idx_subscription_email", "email"),
        Index("idx_subscription_token", "unsubscribe_token"),
    )
    
    def __repr__(self):
        return f"<Subscription(email='{self.email}', type='{self.subscription_type}', subscribed={self.is_subscribed})>"
