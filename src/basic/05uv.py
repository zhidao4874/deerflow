"""
1、管理python版本
uv可以管理python版本，而无需手动安装python
查看可用的python版本：uv python list
安装特定版本的python：uv python install 3.12
为当前项目设置python：uv python pin 3.12，如果是全局设置，则加上--global
查看当前项目python路径：uv python find

2、管理虚拟环境
在当前目录下创建虚拟环境：uv venv
使用特定python版本创建虚拟环境：uv venv --python 3.12
激活虚拟环境，会进入venv的环境
# macOS / Linux
source .venv/bin/activate

# Windows（PowerShell）
.venv\Scripts\activate

退出虚拟环境：deactivte



3、uv包管理
uv提供了与pip完全一样的管理接口
安装最新版本：uv pip install requests
安装特定版本：uv pip install requests==2.31.0
从requirements.txt 批量安装：uv pip install -r requirements.txt
卸载包：uv pip uninstall requests
查看已安装包：v pip list


4、项目管理
uv 支持以pyproject.toml为中心的现代项目管理方式，这是比pip模式更推荐的使用方法，尤其适合团队协作和多环境部署。
初始化项目：uv init deerflow，会创建一个新的目录，该路径下为初始的uv项目管理目录
在已有项目目录下初始化：uv init --lib


"""