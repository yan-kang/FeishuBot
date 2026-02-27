import json
import os
from typing import Dict, Any, Optional, List

class JsonHelper:
    """JSON辅助工具类"""
    
    @staticmethod
    def LoadJsonFile(file_path: str) -> Optional[Dict[str, Any]]:
        """加载JSON文件
        
        Args:
            file_path: JSON文件路径
            
        Returns:
            JSON数据字典，如果文件不存在或解析失败则返回None
        """
        if not os.path.exists(file_path):
            return None
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data
        except Exception as e:
            print(f"加载JSON文件失败: {e}")
            return None
    
    @staticmethod
    def SaveJsonFile(file_path: str, data: Dict[str, Any]) -> bool:
        """保存JSON文件
        
        Args:
            file_path: JSON文件路径
            data: 要保存的数据字典
            
        Returns:
            如果保存成功则返回True，否则返回False
        """
        try:
            # 确保目录存在
            directory = os.path.dirname(file_path)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存JSON文件失败: {e}")
            return False
    
    @staticmethod
    def UpdateJsonFile(file_path: str, key: str, value: Any) -> bool:
        """更新JSON文件中的指定键值
        
        Args:
            file_path: JSON文件路径
            key: 要更新的键
            value: 新的值
            
        Returns:
            如果更新成功则返回True，否则返回False
        """
        data = JsonHelper.LoadJsonFile(file_path)
        if data is None:
            data = {}
        
        data[key] = value
        return JsonHelper.SaveJsonFile(file_path, data)
    
    @staticmethod
    def MergeJsonFiles(file_path1: str, file_path2: str, output_path: str) -> bool:
        """合并两个JSON文件
        
        Args:
            file_path1: 第一个JSON文件路径
            file_path2: 第二个JSON文件路径
            output_path: 输出文件路径
            
        Returns:
            如果合并成功则返回True，否则返回False
        """
        data1 = JsonHelper.LoadJsonFile(file_path1)
        data2 = JsonHelper.LoadJsonFile(file_path2)
        
        if data1 is None:
            data1 = {}
        if data2 is None:
            data2 = {}
        
        merged_data = {**data1, **data2}
        return JsonHelper.SaveJsonFile(output_path, merged_data)
    
    @staticmethod
    def ValidateJsonStructure(data: Dict[str, Any], required_fields: List[str]) -> bool:
        """验证JSON数据结构是否包含所有必需的字段
        
        Args:
            data: JSON数据字典
            required_fields: 必需的字段列表
            
        Returns:
            如果包含所有必需字段则返回True，否则返回False
        """
        if not data:
            return False
        
        for field in required_fields:
            if field not in data:
                return False
        
        return True
    
    @staticmethod
    def PrettyPrintJson(data: Dict[str, Any]) -> str:
        """美化打印JSON数据
        
        Args:
            data: JSON数据字典
            
        Returns:
            美化后的JSON字符串
        """
        try:
            return json.dumps(data, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"美化JSON失败: {e}")
            return str(data)
