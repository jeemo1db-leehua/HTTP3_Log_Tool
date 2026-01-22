import sys
import os
import platform
import subprocess
import time
import re

def get_adb_path():
    # PyInstaller 打包后，资源会被解压到 sys._MEIPASS 目录下
    if getattr(sys, 'frozen', False):
        base_dir = sys._MEIPASS
    else:
        base_dir = os.path.dirname(os.path.abspath(__file__))

    system = platform.system()
    if system == 'Windows':
        # 注意：打包后我们会把 adb 直接放在内部根目录，所以路径变简单了
        adb_path = os.path.join(base_dir, 'adb.exe')
    elif system == 'Darwin':
        adb_path = os.path.join(base_dir, 'adb')
    else:
        adb_path = os.path.join(base_dir, 'adb')

    return adb_path

def log_print(message: str):
    print(message)


def get_device() -> str:
    popenResult = os.popen(f"{get_adb_path()} devices")
    line_list = popenResult.readlines()
    device_list = []
    for device in line_list:
        if "List of devices" not in device:
            if "device" in device:
                realDevice = device.split("\t")
                device_list.append(realDevice[0])
    if len(device_list) > 0:
        input_str = "当前存在多个设备 请选择 设备:\n"
        for index, values in enumerate(device_list):
            input_str = input_str + f"{index} " + values + "\n"
        try:
            if len(device_list) == 1:
                default_serial = device_list[0]
            else:
                number = int(input(input_str))
                default_serial = device_list[number]
            return default_serial
        except Exception as e:
            print("输入非法 程序退出")
            exit(0)
            pass
        log_print(f"最终获取到的序列号:{default_serial}")
    else:
        log_print("未检测到设备")
        return ""


if __name__ == '__main__':
    device = get_device()
    if len(device) == 0:
        print("重启连接服务")
        os.system(f"{get_adb_path()}  kill-server")
        device = get_device()
        if len(device) == 0:
            print("尝试连接mumu模拟器")
            os.system(f"{get_adb_path()} connect 127.0.0.1:7555")
        device = get_device()
        if len(device) == 0:
            print("尝试连接夜神模拟器")
            os.system(f"{get_adb_path()} connect 127.0.0.1:62001")
        device = get_device()

    print("\n" + "=" * 50)
    print(f"🚀 HTTP/3 深度调试模式已启动")
    print(f"📱 正在监听设备: {device if device else '未发现设备'}")
    # print(f"🔍 过滤关键字: HTTP3_DEBUG")
    print("=" * 50)

    if len(device) == 0:
        print("============无法连接设备,请确认是否打开adb 调试模式========")
        time.sleep(8)
    else:
        print(f"获取设备号:{device}")
        os.system(f"{get_adb_path()} -s {device} logcat -c")
        print("------------清空历史日志记录-------------")
        os.system(f"{get_adb_path()} -s {device} logcat -s HTTP3_DEBUG -v raw")
