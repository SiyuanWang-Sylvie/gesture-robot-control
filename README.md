\# Gesture-Controlled Robot System



基于手势识别的虚拟机器人控制系统 —— 面向家庭助老场景的应用探索



\## 项目简介

本项目通过普通摄像头实时捕捉用户手势，利用 MediaPipe 提取手部关键点并结合几何规则判断手势意图，控制虚拟机器人在二维空间中移动，并附带一款认知训练小游戏。



应用场景定位：面向家庭助老与失能辅助场景，为手部活动受限但仍有大幅动作能力的老年人提供非接触式的设备控制方案。



\## 支持的手势



| 手势 | 指令 | 功能 |

|------|------|------|

| 手掌张开 | FORWARD | 前进 |

| 竖起大拇指 | BACKWARD | 后退 |

| 握拳 | STOP | 停止 |

| 食指指向左 | LEFT | 左移 |

| 食指指向右 | RIGHT | 右移 |



\## 项目结构

gesture\_robot/

├── main.py # 主程序（机器人控制）

├── game.py # 认知训练小游戏

├── config.py # 统一配置

├── gesture\_recognizer.py # 手势识别核心算法

├── robot\_controller.py # 机器人控制模块

├── hand\_landmarker.task # MediaPipe 模型文件

├── requirements.txt # 依赖列表

└── README.md # 本文件





\## 安装与运行



\### 环境要求

\- Python 3.9+

\- 摄像头（内置或外接均可）



\### 安装步骤



```bash

\# 1. 克隆仓库

git clone https://github.com/SiyuanWang-Sylvie/gesture-robot-control.git

cd gesture-robot-control



\# 2. 创建虚拟环境

python -m venv venv

\# Windows:

venv\\Scripts\\activate

\# Mac/Linux:

\# source venv/bin/activate



\# 3. 安装依赖

pip install -r requirements.txt



\# 4. 运行

python main.py

运行游戏：python game.py



\## 测试结果

在 8 种环境条件下（不同光照、距离、角度）对 5 种手势进行测试，每种手势测试 10 次，共 400 次识别实验：



| 手势 | 准确率 |

|------|--------|

| FORWARD | 97.5% |

| BACKWARD | 55.0% |

| STOP | 95.0% |

| LEFT | 90.0% |

| RIGHT | 92.5% |

| \*\*整体\*\* | \*\*86.0%\*\* |



BACKWARD（竖大拇指）在远距离下准确率较低，建议使用时保持手部与摄像头距离在 30-50cm 之间。



\## 技术栈

Python 3.11+

OpenCV（摄像头调用与图像预处理）

MediaPipe（手部关键点提取）

Pygame（虚拟机器人可视化与游戏界面）



\## 联系方式

1337978@wku.edu.cn



\## License

MIT License



