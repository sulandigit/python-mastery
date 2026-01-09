"""
邮件模板模型
"""
import enum
from sqlalchemy import Column, String, Text, JSON, Boolean, Enum, Index
from sqlalchemy.orm import relationship
from email_service.models.base import Base, UUIDMixin, TimestampMixin


class TemplateCategory(str, enum.Enum):
    """模板类别"""
    TRANSACTIONAL = "transactional"  # 事务性邮件
    MARKETING = "marketing"  # 营销邮件


class EmailTemplate(Base, UUIDMixin, TimestampMixin):
    """邮件模板"""
    __tablename__ = "email_templates"
    
    name = Column(String(255), nullable=False, comment="模板名称")
    slug = Column(String(100), unique=True, nullable=False, index=True, comment="唯一标识符")
    subject_template = Column(String(500), nullable=False, comment="主题模板")
    html_body_template = Column(Text, nullable=False, comment="HTML 邮件体模板")
    text_body_template = Column(Text, nullable=True, comment="纯文本邮件体模板")
    variables = Column(JSON, nullable=True, default=list, comment="变量列表")
    category = Column(Enum(TemplateCategory), nullable=False, default=TemplateCategory.TRANSACTIONAL, comment="模板类别")
    is_active = Column(Boolean, default=True, nullable=False, comment="是否启用")
    
    # 关系
    emails = relationship("EmailMessage", back_populates="template")
    
    # 索引
    __table_args__ = (
        Index("idx_template_category", "category"),
        Index("idx_template_is_active", "is_active"),
    )
    
    def __repr__(self):
        return f"<EmailTemplate(id={self.id}, slug='{self.slug}', category='{self.category}')>"
