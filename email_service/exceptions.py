"""
自定义异常类

定义邮件服务系统中的所有异常类型
"""


class EmailServiceException(Exception):
    """邮件服务基础异常"""
    pass


class ConfigurationError(EmailServiceException):
    """配置错误"""
    pass


class ProviderException(EmailServiceException):
    """邮件提供商异常基类"""
    pass


class ProviderAuthenticationError(ProviderException):
    """提供商认证失败（永久错误）"""
    pass


class TemporaryProviderError(ProviderException):
    """临时提供商错误（可重试）"""
    pass


class FatalProviderError(ProviderException):
    """致命提供商错误（不可重试，如无效收件人）"""
    pass


class TemplateException(EmailServiceException):
    """模板异常"""
    pass


class TemplateNotFoundError(TemplateException):
    """模板未找到"""
    pass


class TemplateRenderError(TemplateException):
    """模板渲染错误"""
    pass


class ValidationError(EmailServiceException):
    """数据验证错误"""
    pass


class SubscriptionException(EmailServiceException):
    """订阅管理异常"""
    pass


class UnsubscribedRecipientError(SubscriptionException):
    """收件人已退订"""
    pass


class TrackingException(EmailServiceException):
    """追踪异常"""
    pass


class DatabaseException(EmailServiceException):
    """数据库操作异常"""
    pass
