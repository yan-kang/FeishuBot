from dataclasses import dataclass, field
from typing import Dict, Any, Optional, List
from enum import Enum

class TaskType(Enum):
    """任务类型枚举"""
    DAILY = "日常任务"
    MAIN = "主线任务"
    SIDE = "支线任务"

class TaskStatus(Enum):
    """任务状态枚举"""
    NOT_STARTED = "未开始"
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"
    REWARDED = "已领取奖励"

@dataclass
class Task:
    """任务类"""
    mId: int                         # 任务ID
    mName: str                       # 任务名称
    mType: TaskType                  # 任务类型
    mDesc: str                       # 任务描述
    mTarget: Dict[str, int]          # 任务目标 {目标类型: 目标数量}
    mProgress: Dict[str, int]        # 任务进度 {目标类型: 当前数量}
    mRewards: Dict[str, int]         # 任务奖励 {奖励类型: 奖励数量}
    mStatus: TaskStatus              # 任务状态
    mLevelRequirement: int = 1       # 任务等级要求
    
    def __post_init__(self):
        """初始化后处理
        
        确保进度字典不为空
        """
        if not self.mProgress:
            self.mProgress = {}
            for target_type in self.mTarget:
                self.mProgress[target_type] = 0
    
    def UpdateProgress(self, target_type: str, amount: int) -> bool:
        """更新任务进度
        
        Args:
            target_type: 目标类型
            amount: 增加的数量
            
        Returns:
            如果任务完成则返回True，否则返回False
        """
        if self.mStatus in [TaskStatus.COMPLETED, TaskStatus.REWARDED]:
            return False
        
        if target_type in self.mTarget:
            current_progress = self.mProgress.get(target_type, 0)
            new_progress = min(current_progress + amount, self.mTarget[target_type])
            self.mProgress[target_type] = new_progress
            
            # 检查任务是否完成
            if self.IsCompleted():
                self.mStatus = TaskStatus.COMPLETED
                return True
        
        return False
    
    def IsCompleted(self) -> bool:
        """检查任务是否完成
        
        Returns:
            如果任务完成则返回True，否则返回False
        """
        for target_type, target_amount in self.mTarget.items():
            if self.mProgress.get(target_type, 0) < target_amount:
                return False
        return True
    
    def CanClaimReward(self) -> bool:
        """检查是否可以领取奖励
        
        Returns:
            如果可以领取奖励则返回True，否则返回False
        """
        return self.mStatus == TaskStatus.COMPLETED
    
    def ClaimReward(self) -> Dict[str, int]:
        """领取任务奖励
        
        Returns:
            任务奖励字典
        """
        if not self.CanClaimReward():
            return {}
        
        self.mStatus = TaskStatus.REWARDED
        return self.mRewards
    
    def GetStatus(self) -> Dict[str, Any]:
        """获取任务状态
        
        Returns:
            任务状态字典
        """
        return {
            "编号": self.mId,
            "名称": self.mName,
            "类型": self.mType.value,
            "描述": self.mDesc,
            "目标": self.mTarget,
            "进度": self.mProgress,
            "奖励": self.mRewards,
            "状态": self.mStatus.value,
            "等级要求": self.mLevelRequirement
        }
    
    def ToDict(self) -> Dict[str, Any]:
        """转换为字典格式，用于保存数据
        
        Returns:
            任务数据字典
        """
        return {
            "id": self.mId,
            "name": self.mName,
            "type": self.mType.name,
            "desc": self.mDesc,
            "target": self.mTarget,
            "progress": self.mProgress,
            "rewards": self.mRewards,
            "status": self.mStatus.name,
            "level_requirement": self.mLevelRequirement
        }
    
    @classmethod
    def FromDict(cls, data: Dict[str, Any]) -> "Task":
        """从字典创建任务对象
        
        Args:
            data: 任务数据字典
            
        Returns:
            任务对象
        """
        # 解析枚举类型
        type_name = data.get("type", "DAILY")
        status_name = data.get("status", "NOT_STARTED")
        
        try:
            task_type = TaskType[type_name]
            task_status = TaskStatus[status_name]
        except ValueError:
            task_type = TaskType.DAILY
            task_status = TaskStatus.NOT_STARTED
        
        return cls(
            mId=data.get("id", 0),
            mName=data.get("name", "未知任务"),
            mType=task_type,
            mDesc=data.get("desc", ""),
            mTarget=data.get("target", {}),
            mProgress=data.get("progress", {}),
            mRewards=data.get("rewards", {}),
            mStatus=task_status,
            mLevelRequirement=data.get("level_requirement", 1)
        )
