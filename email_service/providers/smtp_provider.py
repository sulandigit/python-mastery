"""
SMTP 邮件提供商实现

支持标准 SMTP 协议发送邮件（Gmail, Outlook, 自建 SMTP 服务器等）
"""
import asyncio
import logging
from typing import Dict, Any
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

try:
    import aiosmtplib
    from aiosmtplib import SMTPException, SMTPAuthenticationError, SMTPServerDisconnected
except ImportError:
    raise ImportError("aiosmtplib is required for SMTP provider. Install it with: pip install aiosmtplib")

from email_service.providers.base import EmailProvider, ProviderResponse, EmailData, ErrorType
from email_service.exceptions import (
    ProviderAuthenticationError,
    TemporaryProviderError,
    FatalProviderError
)


logger = logging.getLogger(__name__)


class SMTPProvider(EmailProvider):
    """
    SMTP 邮件提供商
    
    支持标准 SMTP 协议，使用 aiosmtplib 实现异步发送
    """
    
    def __init__(self, config: Dict[str, Any], priority: int = 1):
        """
        初始化 SMTP 提供商
        
        Args:
            config: 配置字典，必须包含:
                - host: SMTP 服务器地址
                - port: SMTP 端口（默认 587）
                - username: SMTP 用户名
                - password: SMTP 密码
                - use_tls: 是否使用 TLS（默认 True）
                - timeout: 连接超时时间（默认 10 秒）
            priority: 优先级
        """
        super().__init__(config, priority)
        
        # 验证必需配置
        self._validate_config()
        
        # SMTP 配置
        self.host = config['host']
        self.port = config.get('port', 587)
        self.username = config['username']
        self.password = config['password']
        self.use_tls = config.get('use_tls', True)
        self.timeout = config.get('timeout', 10)
    
    def _validate_config(self):
        """验证配置完整性"""
        required_fields = ['host', 'username', 'password']
        for field in required_fields:
            if field not in self.config:
                raise ValueError(f"SMTPProvider requires '{field}' in config")
    
    async def send(self, email_data: EmailData) -> ProviderResponse:
        """
        发送邮件
        
        Args:
            email_data: 邮件数据
            
        Returns:
            ProviderResponse: 发送结果
        """
        try:
            # 构建邮件消息
            message = self.build_email_message(email_data)
            
            # 异步发送
            logger.info(f"Sending email via SMTP to {email_data.recipient}")
            
            async with aiosmtplib.SMTP(
                hostname=self.host,
                port=self.port,
                timeout=self.timeout,
                use_tls=self.use_tls
            ) as smtp:
                # 登录
                await smtp.login(self.username, self.password)
                
                # 发送邮件
                response = await smtp.send_message(message)
                
                # 提取消息 ID
                message_id = message.get('Message-ID', str(response))
                
                logger.info(f"Email sent successfully via SMTP: {message_id}")
                
                return ProviderResponse(
                    success=True,
                    provider_name=self.provider_name,
                    message_id=message_id,
                    metadata={
                        'smtp_response': str(response),
                        'host': self.host,
                        'port': self.port
                    }
                )
        
        except SMTPAuthenticationError as e:
            # 认证失败 - 永久错误
            logger.error(f"SMTP authentication failed: {e}")
            raise ProviderAuthenticationError(f"SMTP authentication failed: {e}")
        
        except SMTPServerDisconnected as e:
            # 服务器断开连接 - 临时错误
            logger.warning(f"SMTP server disconnected: {e}")
            raise TemporaryProviderError(f"SMTP server disconnected: {e}")
        
        except asyncio.TimeoutError as e:
            # 超时 - 临时错误
            logger.warning(f"SMTP connection timeout: {e}")
            raise TemporaryProviderError(f"SMTP connection timeout: {e}")
        
        except SMTPException as e:
            # 其他 SMTP 错误
            error_msg = str(e).lower()
            
            # 判断是否为致命错误（无效收件人等）
            if any(keyword in error_msg for keyword in ['invalid', 'recipient', 'mailbox', 'does not exist']):
                logger.error(f"Fatal SMTP error (invalid recipient): {e}")
                raise FatalProviderError(f"Invalid recipient: {e}")
            
            # 默认为临时错误
            logger.warning(f"SMTP error (retryable): {e}")
            raise TemporaryProviderError(f"SMTP error: {e}")
        
        except Exception as e:
            # 未预期的错误
            logger.exception(f"Unexpected error in SMTP provider: {e}")
            return ProviderResponse(
                success=False,
                provider_name=self.provider_name,
                error_message=f"Unexpected error: {str(e)}",
                error_type=ErrorType.TEMPORARY
            )
    
    async def verify_connection(self) -> bool:
        """
        验证 SMTP 连接
        
        Returns:
            bool: 连接是否成功
        """
        try:
            async with aiosmtplib.SMTP(
                hostname=self.host,
                port=self.port,
                timeout=self.timeout,
                use_tls=self.use_tls
            ) as smtp:
                await smtp.login(self.username, self.password)
                logger.info(f"SMTP connection verified: {self.host}:{self.port}")
                return True
        
        except Exception as e:
            logger.error(f"SMTP connection verification failed: {e}")
            return False
    
    def handle_error(self, exception: Exception) -> ErrorType:
        """
        分类 SMTP 错误
        
        Args:
            exception: 捕获的异常
            
        Returns:
            ErrorType: 错误类型
        """
        if isinstance(exception, SMTPAuthenticationError):
            return ErrorType.PERMANENT
        
        if isinstance(exception, (SMTPServerDisconnected, asyncio.TimeoutError)):
            return ErrorType.TEMPORARY
        
        if isinstance(exception, SMTPException):
            error_msg = str(exception).lower()
            if any(keyword in error_msg for keyword in ['invalid', 'recipient', 'mailbox']):
                return ErrorType.FATAL
            return ErrorType.TEMPORARY
        
        # 调用父类默认处理
        return super().handle_error(exception)
    
    def __repr__(self):
        return f"<SMTPProvider(host='{self.host}', port={self.port}, priority={self.priority})>"
