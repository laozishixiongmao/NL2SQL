"""
Ollama配置模块
"""

import os
from typing import Dict, Any


class OllamaConfig:
    """Ollama配置类"""
    
    def __init__(self):
        # Ollama服务器配置
        self.host = os.getenv('OLLAMA_HOST', 'http://localhost:11435')
        self.model = os.getenv('OLLAMA_MODEL', 'qwen2.5-coder:3b')
        
        # 生成参数
        self.temperature = float(os.getenv('OLLAMA_TEMPERATURE', '0.1'))
        self.max_tokens = int(os.getenv('OLLAMA_MAX_TOKENS', '1000'))
        
        # 超时设置
        self.timeout = int(os.getenv('OLLAMA_TIMEOUT', '60'))
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'host': self.host,
            'model': self.model,
            'temperature': self.temperature,
            'max_tokens': self.max_tokens,
            'timeout': self.timeout
        }


# 全局配置实例
ollama_config = OllamaConfig()