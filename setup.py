# -*- coding: utf-8 -*-
"""
NetPort Monitor 安装脚本

用于创建可分发的Python包
"""

from setuptools import setup, find_packages
import os

# 读取README文件
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# 读取requirements.txt
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

# 读取版本信息
def get_version():
    version_file = os.path.join("src", "__init__.py")
    with open(version_file, "r", encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("__version__"):
                return line.split('"')[1]
    return "1.0.0"

setup(
    name="netport-monitor",
    version=get_version(),
    author="NetPort Team",
    author_email="dev@netport.local",
    description="一个现代化、美观的跨平台桌面端口监控管理程序",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/netport/netport-monitor",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: System :: Monitoring",
        "Topic :: System :: Networking :: Monitoring",
        "Topic :: System :: Systems Administration",
        "Topic :: Utilities",
        "Environment :: X11 Applications :: Qt",
    ],
    python_requires=">=3.7",
    install_requires=read_requirements(),
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-qt>=4.0",
            "pytest-cov>=2.0",
            "black>=21.0",
            "flake8>=3.8",
            "mypy>=0.800",
        ],
        "build": [
            "pyinstaller>=4.0",
            "wheel>=0.36",
            "twine>=3.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "netport-monitor=main:main",
        ],
        "gui_scripts": [
            "netport-monitor-gui=main:main",
        ],
    },
    package_data={
        "src": [
            "ui/resources/*",
            "ui/icons/*",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords=[
        "port monitor",
        "network monitoring", 
        "process manager",
        "firewall",
        "system administration",
        "PyQt6",
        "cross-platform",
    ],
    project_urls={
        "Bug Reports": "https://github.com/netport/netport-monitor/issues",
        "Source": "https://github.com/netport/netport-monitor",
        "Documentation": "https://github.com/netport/netport-monitor/wiki",
    },
)