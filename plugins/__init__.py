"""插件包"""

from .help_plugin import plugin as help_plugin
from .echo_plugin import plugin as echo_plugin
from .status_plugin import plugin as status_plugin
from .douluo_plugin import plugin as douluo_plugin
from .admin_plugin import plugin as admin_plugin

# 导出所有插件
__all__ = ["help_plugin", "echo_plugin", "status_plugin", "douluo_plugin", "admin_plugin"]
