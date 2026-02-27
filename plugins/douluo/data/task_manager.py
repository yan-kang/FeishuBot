from typing import Dict, List, Optional
import json
import os
from douluo.core.task import Task, TaskType, TaskStatus

class TaskManager:
    """任务管理器类"""
    
    def __init__(self, data_file: str = None):
        if data_file is None:
            data_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")
        """初始化任务管理器
        
        Args:
            data_file: 任务数据文件路径
        """
        self.mDataFile = data_file
        self.mTasks: Dict[int, Task] = {}
        self.mNextTaskId = 1
        
        # 加载任务数据
        self.LoadTasks()
    
    def LoadTasks(self) -> None:
        """加载任务数据
        
        从JSON文件中加载任务数据
        """
        if os.path.exists(self.mDataFile):
            try:
                with open(self.mDataFile, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for task_data in data.get("tasks", []):
                        task = Task.FromDict(task_data)
                        self.mTasks[task.mId] = task
                        if task.mId >= self.mNextTaskId:
                            self.mNextTaskId = task.mId + 1
            except Exception as e:
                print(f"加载任务数据失败: {e}")
        
        # 如果没有任务数据，初始化默认任务
        if not self.mTasks:
            self.InitDefaultTasks()
    
    def InitDefaultTasks(self) -> None:
        """初始化默认任务
        
        创建一些默认的任务
        """
        default_tasks = [
            {
                "id": 1,
                "name": "每日签到",
                "type": "DAILY",
                "desc": "完成每日签到",
                "target": {"sign_in": 1},
                "progress": {},
                "rewards": {"gold": 50, "exp": 50},
                "status": "NOT_STARTED",
                "level_requirement": 1
            },
            {
                "id": 2,
                "name": "修炼达人",
                "type": "DAILY",
                "desc": "进行3次修炼",
                "target": {"cultivation": 3},
                "progress": {},
                "rewards": {"gold": 100, "exp": 100},
                "status": "NOT_STARTED",
                "level_requirement": 1
            },
            {
                "id": 3,
                "name": "猎魂新手",
                "type": "DAILY",
                "desc": "猎杀1只魂兽",
                "target": {"hunt_soul": 1},
                "progress": {},
                "rewards": {"gold": 150, "exp": 150},
                "status": "NOT_STARTED",
                "level_requirement": 1
            },
            {
                "id": 4,
                "name": "消费达人",
                "type": "DAILY",
                "desc": "消费100金币",
                "target": {"spend_gold": 100},
                "progress": {},
                "rewards": {"gold": 20, "exp": 50},
                "status": "NOT_STARTED",
                "level_requirement": 1
            },
            {
                "id": 5,
                "name": "初入斗罗",
                "type": "MAIN",
                "desc": "创建角色并达到10级",
                "target": {"reach_level": 10},
                "progress": {},
                "rewards": {"gold": 500, "exp": 500, "soul_stone": 10},
                "status": "NOT_STARTED",
                "level_requirement": 1
            }
        ]
        
        for task_data in default_tasks:
            task = Task.FromDict(task_data)
            self.mTasks[task.mId] = task
            if task.mId >= self.mNextTaskId:
                self.mNextTaskId = task.mId + 1
        
        # 保存默认任务数据
        self.SaveTasks()
    
    def SaveTasks(self) -> None:
        """保存任务数据
        
        将任务数据保存到JSON文件中
        """
        try:
            # 确保目录存在
            directory = os.path.dirname(self.mDataFile)
            if directory and not os.path.exists(directory):
                os.makedirs(directory)
            
            data = {
                "tasks": [task.ToDict() for task in self.mTasks.values()]
            }
            
            with open(self.mDataFile, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存任务数据失败: {e}")
    
    def GetTask(self, task_id: int) -> Optional[Task]:
        """获取任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            任务对象，如果不存在则返回None
        """
        return self.mTasks.get(task_id)
    
    def GetTasksByType(self, task_type: TaskType) -> List[Task]:
        """根据类型获取任务
        
        Args:
            task_type: 任务类型
            
        Returns:
            任务列表
        """
        return [task for task in self.mTasks.values() if task.mType == task_type]
    
    def GetAllTasks(self) -> List[Task]:
        """获取所有任务
        
        Returns:
            任务列表
        """
        return list(self.mTasks.values())
    
    def GetAvailableTasks(self, player_level: int) -> List[Task]:
        """获取玩家可用的任务
        
        Args:
            player_level: 玩家等级
            
        Returns:
            可用的任务列表
        """
        return [task for task in self.mTasks.values() if task.mLevelRequirement <= player_level]
    
    def CreateTask(self, task_data: Dict) -> Task:
        """创建任务
        
        Args:
            task_data: 任务数据
            
        Returns:
            任务对象
        """
        # 分配任务ID
        task_id = self.mNextTaskId
        self.mNextTaskId += 1
        
        # 创建任务
        task_data["id"] = task_id
        task = Task.FromDict(task_data)
        self.mTasks[task_id] = task
        
        # 保存任务数据
        self.SaveTasks()
        
        return task
    
    def RemoveTask(self, task_id: int) -> bool:
        """移除任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            如果移除成功则返回True，否则返回False
        """
        if task_id in self.mTasks:
            del self.mTasks[task_id]
            self.SaveTasks()
            return True
        return False
    
    def UpdateTask(self, task: Task) -> bool:
        """更新任务
        
        Args:
            task: 任务对象
            
        Returns:
            如果更新成功则返回True，否则返回False
        """
        if task.mId in self.mTasks:
            self.mTasks[task.mId] = task
            self.SaveTasks()
            return True
        return False
    
    def ResetDailyTasks(self) -> None:
        """重置日常任务
        
        将所有日常任务的状态重置为未开始
        """
        for task in self.mTasks.values():
            if task.mType == TaskType.DAILY:
                task.mStatus = TaskStatus.NOT_STARTED
                task.mProgress = {}
                for target_type in task.mTarget:
                    task.mProgress[target_type] = 0
        
        self.SaveTasks()
