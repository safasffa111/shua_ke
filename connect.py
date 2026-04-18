"""
浏览器连接模块

本模块用于创建和管理浏览器驱动实例，支持Edge浏览器的连接和配置。

使用说明：
1. 安装依赖：pip install selenium
2. 下载EdgeDriver：https://developer.microsoft.com/en-us/microsoft-edge/tools/webdriver/
   - 确保EdgeDriver版本与本地Edge浏览器版本匹配
   - 将EdgeDriver放在系统PATH中或在初始化时指定路径
3. 导入本模块：from connect import BrowserConnector
4. 创建浏览器实例：connector = BrowserConnector()
5. 获取驱动：driver = connector.get_driver()
6. 使用完毕后关闭：connector.close()
"""
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.common.exceptions import WebDriverException

class BrowserConnector:
    """浏览器连接器类"""
    
    def __init__(self, driver_path=None, headless=False, incognito=False, disable_gpu=True, disable_extensions=True):
        """
        初始化浏览器连接器
        
        Args:
            driver_path (str, optional): EdgeDriver路径. Defaults to None.
            headless (bool, optional): 是否使用无头模式. Defaults to False.
            incognito (bool, optional): 是否使用无痕模式. Defaults to False.
            disable_gpu (bool, optional): 是否禁用GPU. Defaults to True.
            disable_extensions (bool, optional): 是否禁用扩展. Defaults to True.
        """
        self.driver_path = driver_path
        self.headless = headless
        self.incognito = incognito
        self.disable_gpu = disable_gpu
        self.disable_extensions = disable_extensions
        self.driver = None
    
    def get_driver(self):
        """
        获取浏览器驱动实例
        
        Returns:
            webdriver.Edge: Edge浏览器驱动实例
        """
        try:
            # 配置Edge选项
            edge_options = Options()
            
            # 添加配置
            if self.headless:
                edge_options.add_argument('--headless')
            
            if self.incognito:
                edge_options.add_argument('--incognito')
            
            if self.disable_gpu:
                edge_options.add_argument('--disable-gpu')
            
            if self.disable_extensions:
                edge_options.add_argument('--disable-extensions')
            
            # 添加其他通用配置
            edge_options.add_argument('--no-sandbox')
            edge_options.add_argument('--window-size=1920,1080')
            edge_options.add_argument('--start-maximized')
            edge_options.add_argument('--disable-dev-shm-usage')
            
            # 创建驱动实例
            if self.driver_path:
                self.driver = webdriver.Edge(executable_path=self.driver_path, options=edge_options)
            else:
                self.driver = webdriver.Edge(options=edge_options)
            
            print("浏览器连接成功")
            return self.driver
        
        except WebDriverException as e:
            print(f"浏览器连接失败: {str(e)}")
            print("请检查EdgeDriver是否正确安装，以及版本是否与Edge浏览器匹配")
            return None
        except Exception as e:
            print(f"发生未知错误: {str(e)}")
            return None
    
    def close(self):
        """
        关闭浏览器驱动
        """
        if self.driver:
            try:
                self.driver.quit()
                print("浏览器已关闭")
            except Exception as e:
                print(f"关闭浏览器时发生错误: {str(e)}")
    
    def is_connected(self):
        """
        检查浏览器是否连接
        
        Returns:
            bool: 浏览器是否连接
        """
        return self.driver is not None

def create_browser(driver_path=None, headless=False, incognito=False):
    """
    创建浏览器实例的便捷函数
    
    Args:
        driver_path (str, optional): EdgeDriver路径. Defaults to None.
        headless (bool, optional): 是否使用无头模式. Defaults to False.
        incognito (bool, optional): 是否使用无痕模式. Defaults to False.
    
    Returns:
        tuple: (driver, connector) - 浏览器驱动实例和连接器实例
    """
    connector = BrowserConnector(driver_path=driver_path, headless=headless, incognito=incognito)
    driver = connector.get_driver()
    return driver, connector

if __name__ == "__main__":
    # 测试浏览器连接
    print("测试浏览器连接...")
    driver, connector = create_browser()
    
    if driver:
        try:
            # 访问测试页面
            driver.get("https://www.baidu.com")
            print(f"当前页面标题: {driver.title}")
        finally:
            # 关闭浏览器
            connector.close()
    else:
        print("浏览器连接失败")
