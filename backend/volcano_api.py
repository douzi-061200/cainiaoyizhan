import os
import requests
from typing import Optional

class VolcanoArkAPI:
    """火山方舟语言模型API调用封装"""
    
    def __init__(self, api_key: Optional[str] = None, 
                 base_url: str = "https://ark.cn-beijing.volces.com/api/v3"):
        """
        初始化API
        
        Args:
            api_key: API密钥，如果为None则从环境变量读取
            base_url: API基础URL
        """
        self.api_key = api_key or os.getenv("VOLCANO_ARK_API_KEY")
        self.base_url = base_url
        self.model = os.getenv("VOLCANO_ARK_MODEL", "seed-llama-3-8b-instruct")
        
    def chat(self, prompt: str, system_prompt: str = None, 
             temperature: float = 0.7, max_tokens: int = 2000) -> str:
        """
        调用语言模型进行对话
        
        Args:
            prompt: 用户提示词
            system_prompt: 系统提示词
            temperature: 温度参数（0-1），控制创造性
            max_tokens: 最大生成token数
            
        Returns:
            str: 模型生成的文本
        """
        if not self.api_key:
            raise ValueError("API密钥未设置，请设置 VOLCANO_ARK_API_KEY 环境变量")
        
        url = f"{self.base_url}/chat/completions"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        data = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        try:
            response = requests.post(url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            result = response.json()
            
            return result.get("choices", [{}])[0].get("message", {}).get("content", "")
        except requests.exceptions.Timeout:
            raise Exception("API调用超时")
        except requests.exceptions.RequestException as e:
            raise Exception(f"API调用失败: {str(e)}")
        except Exception as e:
            raise Exception(f"处理响应失败: {str(e)}")


# 全局API实例
api_instance = None

def get_api_instance() -> VolcanoArkAPI:
    """获取API实例"""
    global api_instance
    if api_instance is None:
        api_instance = VolcanoArkAPI()
    return api_instance


def call_llm(prompt: str, system_prompt: Optional[str] = None) -> str:
    """
    便捷的LLM调用函数
    
    Args:
        prompt: 提示词
        system_prompt: 系统提示词
        
    Returns:
        str: 生成的文本
    """
    api = get_api_instance()
    return api.chat(prompt, system_prompt)
