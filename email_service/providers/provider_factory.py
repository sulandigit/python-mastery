"""
邮件提供商工厂

实现多提供商管理和失败切换机制
"""
import logging
from typing import Dict, List, Optional, Any
from email_service.providers.base import EmailProvider
from email_service.providers.smtp_provider import SMTPProvider
from email_service.exceptions import ConfigurationError


logger = logging.getLogger(__name__)


class ProviderFactory:
    """
    邮件提供商工厂
    
    功能:
    1. 根据配置初始化所有提供商
    2. 按优先级管理提供商
    3. 提供失败切换逻辑
    """
    
    # 提供商类型映射
    PROVIDER_TYPE_MAP = {
        'smtp': SMTPProvider,
        # 未来可扩展其他提供商
        # 'sendgrid': SendGridProvider,
        # 'mailgun': MailgunProvider,
        # 'ses': SESProvider,
    }
    
    def __init__(self, providers_config: List[Dict[str, Any]]):
        """
        初始化提供商工厂
        
        Args:
            providers_config: 提供商配置列表，格式:
                [
                    {
                        "name": "smtp_primary",
                        "type": "smtp",
                        "priority": 1,
                        "config": {...},
                        "enabled": true
                    },
                    ...
                ]
        """
        self.providers: List[EmailProvider] = []
        self._initialize_providers(providers_config)
    
    def _initialize_providers(self, providers_config: List[Dict[str, Any]]):
        """
        初始化所有提供商实例
        
        Args:
            providers_config: 提供商配置列表
        """
        if not providers_config:
            raise ConfigurationError("No email providers configured")
        
        for provider_cfg in providers_config:
            # 跳过未启用的提供商
            if not provider_cfg.get('enabled', True):
                logger.info(f"Skipping disabled provider: {provider_cfg.get('name')}")
                continue
            
            try:
                provider_type = provider_cfg.get('type')
                if not provider_type:
                    logger.error(f"Provider config missing 'type': {provider_cfg}")
                    continue
                
                # 获取提供商类
                provider_class = self.PROVIDER_TYPE_MAP.get(provider_type)
                if not provider_class:
                    logger.error(f"Unknown provider type '{provider_type}'. Available types: {list(self.PROVIDER_TYPE_MAP.keys())}")
                    continue
                
                # 实例化提供商
                provider = provider_class(
                    config=provider_cfg.get('config', {}),
                    priority=provider_cfg.get('priority', 99)
                )
                
                self.providers.append(provider)
                logger.info(f"Initialized provider: {provider_cfg.get('name')} (type={provider_type}, priority={provider.priority})")
            
            except Exception as e:
                logger.exception(f"Failed to initialize provider {provider_cfg.get('name')}: {e}")
                continue
        
        if not self.providers:
            raise ConfigurationError("No valid email providers could be initialized")
        
        # 按优先级排序（数字越小优先级越高）
        self.providers.sort(key=lambda p: p.priority)
        
        logger.info(f"Initialized {len(self.providers)} email provider(s): {[p.provider_name for p in self.providers]}")
    
    def get_provider(self, priority: Optional[int] = None) -> EmailProvider:
        """
        获取指定优先级的提供商
        
        Args:
            priority: 优先级，如果为 None，返回最高优先级的提供商
            
        Returns:
            EmailProvider: 邮件提供商实例
            
        Raises:
            ConfigurationError: 没有可用的提供商
        """
        if not self.providers:
            raise ConfigurationError("No email providers available")
        
        if priority is None:
            # 返回最高优先级（第一个）
            return self.providers[0]
        
        # 查找指定优先级的提供商
        for provider in self.providers:
            if provider.priority == priority:
                return provider
        
        # 如果找不到，返回最接近的
        logger.warning(f"No provider with priority {priority}, using closest match")
        return self.providers[0]
    
    def get_next_provider(self, current_provider_name: str) -> Optional[EmailProvider]:
        """
        获取下一个可用提供商（用于失败切换）
        
        Args:
            current_provider_name: 当前提供商名称
            
        Returns:
            Optional[EmailProvider]: 下一个提供商，如果没有则返回 None
        """
        # 查找当前提供商的索引
        current_index = None
        for i, provider in enumerate(self.providers):
            if provider.provider_name == current_provider_name:
                current_index = i
                break
        
        if current_index is None:
            logger.warning(f"Current provider '{current_provider_name}' not found in provider list")
            return None
        
        # 返回下一个提供商
        if current_index + 1 < len(self.providers):
            next_provider = self.providers[current_index + 1]
            logger.info(f"Switching to next provider: {next_provider.provider_name} (priority={next_provider.priority})")
            return next_provider
        
        logger.warning("No more backup providers available")
        return None
    
    def get_all_providers(self) -> List[EmailProvider]:
        """
        获取所有提供商列表
        
        Returns:
            List[EmailProvider]: 按优先级排序的提供商列表
        """
        return self.providers.copy()
    
    async def verify_all_connections(self) -> Dict[str, bool]:
        """
        验证所有提供商的连接
        
        Returns:
            Dict[str, bool]: 提供商名称 -> 连接状态
        """
        results = {}
        for provider in self.providers:
            try:
                is_connected = await provider.verify_connection()
                results[provider.provider_name] = is_connected
                logger.info(f"Provider {provider.provider_name} connection: {'OK' if is_connected else 'FAILED'}")
            except Exception as e:
                logger.exception(f"Failed to verify connection for {provider.provider_name}: {e}")
                results[provider.provider_name] = False
        
        return results
    
    @classmethod
    def register_provider_type(cls, provider_type: str, provider_class: type):
        """
        动态注册新的提供商类型
        
        Args:
            provider_type: 提供商类型标识符
            provider_class: 提供商类（必须继承自 EmailProvider）
        """
        if not issubclass(provider_class, EmailProvider):
            raise TypeError(f"{provider_class} must inherit from EmailProvider")
        
        cls.PROVIDER_TYPE_MAP[provider_type] = provider_class
        logger.info(f"Registered new provider type: {provider_type} -> {provider_class.__name__}")
    
    def __repr__(self):
        return f"<ProviderFactory(providers={len(self.providers)})>"


# 全局提供商工厂实例（延迟初始化）
_provider_factory: Optional[ProviderFactory] = None


def get_provider_factory() -> ProviderFactory:
    """
    获取全局提供商工厂实例
    
    Returns:
        ProviderFactory: 提供商工厂实例
    """
    global _provider_factory
    
    if _provider_factory is None:
        from email_service.config import settings
        _provider_factory = ProviderFactory(settings.email.providers)
    
    return _provider_factory


def reset_provider_factory():
    """重置全局提供商工厂（用于测试）"""
    global _provider_factory
    _provider_factory = None
