"""
邮件提供商抽象基类

使用策略模式定义邮件提供商接口，支持多提供商切换
"""
import enum
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Any, Optional, List
from email.message import EmailMessage as StdEmailMessage


class ErrorType(str, enum.Enum):
    """错误类型分类"""
    TEMPORARY = "temporary"  # 临时错误，可重试当前提供商
    PERMANENT = "permanent"  # 永久错误，应切换提供商
    FATAL = "fatal"  # 致命错误，不应重试（如无效收件人）


@dataclass
class ProviderResponse:
    """提供商响应"""
    success: bool
    provider_name: str
    message_id: Optional[str] = None
    error_message: Optional[str] = None
    error_type: Optional[ErrorType] = None
    metadata: Optional[Dict[str, Any]] = None


@dataclass
class EmailData:
    """邮件数据结构"""
    recipient: str
    subject: str
    html_body: str
    text_body: Optional[str] = None
    cc: Optional[List[str]] = None
    bcc: Optional[List[str]] = None
    from_email: Optional[str] = None
    from_name: Optional[str] = None
    reply_to: Optional[str] = None
    headers: Optional[Dict[str, str]] = None


class EmailProvider(ABC):
    """
    邮件提供商抽象基类
    
    使用策略模式，所有邮件提供商必须实现此接口
    支持自动注册子类（工厂模式）
    """
    
    # 自动注册所有提供商子类
    _providers: Dict[str, type] = {}
    
    def __init__(self, config: Dict[str, Any], priority: int = 1):
        """
        初始化提供商
        
        Args:
            config: 提供商配置字典
            priority: 优先级（数字越小优先级越高）
        """
        self.config = config
        self.priority = priority
        self.provider_name = self.__class__.__name__
    
    @classmethod
    def __init_subclass__(cls, **kwargs):
        """
        自动注册子类到提供商字典
        
        这是工厂模式的实现，参考项目中的 formatter.py 设计
        """
        super().__init_subclass__(**kwargs)
        if not ABC in cls.__bases__:  # 排除抽象类本身
            cls._providers[cls.__name__] = cls
    
    @abstractmethod
    async def send(self, email_data: EmailData) -> ProviderResponse:
        """
        发送邮件（异步）
        
        Args:
            email_data: 邮件数据
            
        Returns:
            ProviderResponse: 发送结果
            
        Raises:
            ProviderException: 提供商相关异常
        """
        pass
    
    @abstractmethod
    async def verify_connection(self) -> bool:
        """
        验证连接是否正常
        
        Returns:
            bool: 连接是否成功
        """
        pass
    
    def handle_error(self, exception: Exception) -> ErrorType:
        """
        分类错误类型
        
        子类可以重写此方法以提供更精确的错误分类
        
        Args:
            exception: 捕获的异常
            
        Returns:
            ErrorType: 错误类型
        """
        from email_service.exceptions import (
            ProviderAuthenticationError,
            TemporaryProviderError,
            FatalProviderError
        )
        
        if isinstance(exception, ProviderAuthenticationError):
            return ErrorType.PERMANENT
        elif isinstance(exception, TemporaryProviderError):
            return ErrorType.TEMPORARY
        elif isinstance(exception, FatalProviderError):
            return ErrorType.FATAL
        
        # 默认归类为临时错误，允许重试
        return ErrorType.TEMPORARY
    
    def build_email_message(self, email_data: EmailData) -> StdEmailMessage:
        """
        构建标准 EmailMessage 对象
        
        这是一个通用工具方法，供子类使用
        
        Args:
            email_data: 邮件数据
            
        Returns:
            EmailMessage: 标准库 EmailMessage 对象
        """
        from email.mime.multipart import MIMEMultipart
        from email.mime.text import MIMEText
        
        # 创建多部分消息
        msg = MIMEMultipart('alternative')
        
        # 设置基本头部
        msg['Subject'] = email_data.subject
        msg['To'] = email_data.recipient
        msg['From'] = self._format_from_address(email_data)
        
        if email_data.cc:
            msg['Cc'] = ', '.join(email_data.cc)
        if email_data.bcc:
            msg['Bcc'] = ', '.join(email_data.bcc)
        if email_data.reply_to:
            msg['Reply-To'] = email_data.reply_to
        
        # 添加自定义头部
        if email_data.headers:
            for key, value in email_data.headers.items():
                msg[key] = value
        
        # 添加邮件体
        if email_data.text_body:
            text_part = MIMEText(email_data.text_body, 'plain', 'utf-8')
            msg.attach(text_part)
        
        if email_data.html_body:
            html_part = MIMEText(email_data.html_body, 'html', 'utf-8')
            msg.attach(html_part)
        
        return msg
    
    def _format_from_address(self, email_data: EmailData) -> str:
        """
        格式化发件人地址
        
        Args:
            email_data: 邮件数据
            
        Returns:
            str: 格式化的发件人地址
        """
        from_email = email_data.from_email or self.config.get('from_email', 'noreply@example.com')
        from_name = email_data.from_name or self.config.get('from_name', '')
        
        if from_name:
            return f'"{from_name}" <{from_email}>'
        return from_email
    
    @classmethod
    def get_registered_providers(cls) -> Dict[str, type]:
        """
        获取所有已注册的提供商
        
        Returns:
            Dict[str, type]: 提供商名称 -> 提供商类
        """
        return cls._providers.copy()
    
    def __repr__(self):
        return f"<{self.provider_name}(priority={self.priority})>"
