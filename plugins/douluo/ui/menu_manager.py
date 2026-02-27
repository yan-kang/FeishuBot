from typing import Dict, Callable, List, Optional
from douluo.ui.ui_helper import UIHelper

class MenuManager:
    """菜单管理器类"""
    
    def __init__(self):
        """初始化菜单管理器"""
        self.mMenus: Dict[str, Dict[str, Callable]] = {}
        self.mCurrentMenu: str = ""
    
    def AddMenu(self, menu_name: str, options: Dict[str, Callable]) -> None:
        """添加菜单
        
        Args:
            menu_name: 菜单名称
            options: 菜单选项字典，键为选项文本，值为对应的处理函数
        """
        self.mMenus[menu_name] = options
    
    def ShowMenu(self, menu_name: str) -> Optional[str]:
        """显示菜单并处理用户选择
        
        Args:
            menu_name: 要显示的菜单名称
            
        Returns:
            用户选择的选项文本，如果菜单不存在则返回None
        """
        if menu_name not in self.mMenus:
            print(f"菜单 {menu_name} 不存在！")
            return None
        
        self.mCurrentMenu = menu_name
        options = self.mMenus[menu_name]
        
        while True:
            UIHelper.PrintSeparator()
            UIHelper.PrintCenter(menu_name)
            UIHelper.PrintSeparator()
            
            # 显示菜单选项
            for i, (option_text, _) in enumerate(options.items(), 1):
                UIHelper.PrintOption(i, option_text)
            
            UIHelper.PrintSeparator()
            
            # 获取用户选择
            choice = UIHelper.GetIntegerInput("请选择选项", 1, len(options))
            if choice is None:
                continue
            
            # 执行对应的处理函数
            selected_option = list(options.keys())[choice - 1]
            handler = options[selected_option]
            
            try:
                result = handler()
                if result is not None:
                    return selected_option
            except Exception as e:
                print(f"执行选项时出错: {e}")
                
            # 询问是否返回上一级
            back = UIHelper.GetInput("按回车键继续，输入'q'返回上一级")
            if back.lower() == 'q':
                return None
    
    def ShowMainMenu(self) -> str:
        """显示主菜单
        
        Returns:
            用户选择的选项
        """
        return self.ShowMenu("主菜单")
    
    def ShowSubMenu(self, menu_name: str) -> str:
        """显示子菜单
        
        Args:
            menu_name: 子菜单名称
            
        Returns:
            用户选择的选项
        """
        return self.ShowMenu(menu_name)
    
    def GetCurrentMenu(self) -> str:
        """获取当前菜单名称
        
        Returns:
            当前菜单名称
        """
        return self.mCurrentMenu
    
    def HasMenu(self, menu_name: str) -> bool:
        """检查菜单是否存在
        
        Args:
            menu_name: 菜单名称
            
        Returns:
            如果菜单存在则返回True，否则返回False
        """
        return menu_name in self.mMenus
    
    def RemoveMenu(self, menu_name: str) -> None:
        """移除菜单
        
        Args:
            menu_name: 要移除的菜单名称
        """
        if menu_name in self.mMenus:
            del self.mMenus[menu_name]
    
    def UpdateMenuOption(self, menu_name: str, option_text: str, handler: Callable) -> None:
        """更新菜单选项
        
        Args:
            menu_name: 菜单名称
            option_text: 选项文本
            handler: 处理函数
        """
        if menu_name in self.mMenus:
            self.mMenus[menu_name][option_text] = handler
    
    def RemoveMenuOption(self, menu_name: str, option_text: str) -> None:
        """移除菜单选项
        
        Args:
            menu_name: 菜单名称
            option_text: 选项文本
        """
        if menu_name in self.mMenus and option_text in self.mMenus[menu_name]:
            del self.mMenus[menu_name][option_text]
