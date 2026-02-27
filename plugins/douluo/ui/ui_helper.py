class UIHelper:
    """UI辅助工具类"""
    
    @staticmethod
    def PrintSeparator(length: int = 40, char: str = "=") -> None:
        """打印分割线
        
        Args:
            length: 分割线长度
            char: 分割线字符
        """
        print(char * length)
    
    @staticmethod
    def PrintTitle(title: str) -> None:
        """打印标题
        
        Args:
            title: 标题文本
        """
        length = len(title) + 4
        UIHelper.PrintSeparator(length)
        print(f"  {title}  ")
        UIHelper.PrintSeparator(length)
    
    @staticmethod
    def PrintCenter(text: str, width: int = 40) -> None:
        """居中打印文本
        
        Args:
            text: 要打印的文本
            width: 总宽度
        """
        padding = (width - len(text)) // 2
        if padding > 0:
            print(" " * padding + text)
        else:
            print(text)
    
    @staticmethod
    def PrintBox(content: str) -> None:
        """打印带边框的内容
        
        Args:
            content: 要打印的内容
        """
        lines = content.split('\n')
        max_length = max(len(line) for line in lines)
        
        # 打印上边框
        print(f"╔{'═' * (max_length + 2)}╗")
        
        # 打印内容
        for line in lines:
            padding = max_length - len(line)
            print(f"║ {line}{' ' * padding} ║")
        
        # 打印下边框
        print(f"╚{'═' * (max_length + 2)}╝")
    
    @staticmethod
    def PrintProgressBar(current: int, total: int, length: int = 20) -> None:
        """打印进度条
        
        Args:
            current: 当前值
            total: 总值
            length: 进度条长度
        """
        if total == 0:
            progress = 0
        else:
            progress = min(current / total, 1.0)
        
        filled_length = int(length * progress)
        bar = "█" * filled_length + "░" * (length - filled_length)
        percentage = int(progress * 100)
        print(f"[{bar}] {percentage}%", end="\r")
        
        if current >= total:
            print()
    
    @staticmethod
    def PrintOption(option: int, text: str) -> None:
        """打印选项
        
        Args:
            option: 选项编号
            text: 选项文本
        """
        print(f"{option}. {text}")
    
    @staticmethod
    def PrintKeyValue(key: str, value: str, indent: int = 2) -> None:
        """打印键值对
        
        Args:
            key: 键
            value: 值
            indent: 缩进空格数
        """
        print(" " * indent + f"{key}: {value}")
    
    @staticmethod
    def GetInput(prompt: str) -> str:
        """获取用户输入
        
        Args:
            prompt: 提示文本
            
        Returns:
            用户输入的字符串
        """
        return input(f"{prompt}: ").strip()
    
    @staticmethod
    def GetIntegerInput(prompt: str, min_value: int = None, max_value: int = None) -> int:
        """获取整数输入
        
        Args:
            prompt: 提示文本
            min_value: 最小值
            max_value: 最大值
            
        Returns:
            用户输入的整数
        """
        while True:
            try:
                input_str = UIHelper.GetInput(prompt)
                value = int(input_str)
                
                if min_value is not None and value < min_value:
                    print(f"输入值不能小于{min_value}！")
                    continue
                
                if max_value is not None and value > max_value:
                    print(f"输入值不能大于{max_value}！")
                    continue
                
                return value
            except ValueError:
                print("请输入有效的整数！")
                continue
    
    @staticmethod
    def GetChoiceInput(prompt: str, choices: list) -> str:
        """获取选择输入
        
        Args:
            prompt: 提示文本
            choices: 可选值列表
            
        Returns:
            用户选择的值
        """
        while True:
            input_str = UIHelper.GetInput(prompt)
            if input_str in choices:
                return input_str
            else:
                print(f"请从以下选项中选择: {', '.join(choices)}")
                continue
