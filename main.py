from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from connect import create_browser
import time
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains


NEXT_BTN_XPATH = '//*[@id="prevNextFocusNext"]'# 下一节xpath
OPEN_BTN_XPATH = '//*[@id="video"]/button'
NEXT_TWO_XPATH = '//*[@id="mainid"]/div[1]/div/div[3]/a[2]'#下一节第二级xpath 
IFRAME_ID = "iframe"  # ⚠️ 这里改成你实际的视频iframe id！
total_time_xpath = '//*[@id="video"]//div[4]/span[2]'
current_time_xpath = '//*[@id="video"]//div[2]/span[2]'
check_interval = 2  # 每2秒检查一次进度，不用改太小占用资源
end_threshold = 2   # 误差阈值：当前距离总时长小于2秒就判定结束，可根据情况调整
load_wait_time = 3  # 视频加载等待时间，可根据情况调整

# 辅助函数：把"01:23"（分:秒）或"01:23:45"（时:分:秒）格式的文本转成总秒数
def parse_time(time_text):
    time_text = time_text.strip()
    if not time_text:
        return 0
    parts = time_text.split(':')
    try:
        if len(parts) == 2:
            return int(parts[0]) * 60 + int(parts[1])
        elif len(parts) == 3:
            return int(parts[0]) * 3600 + int(parts[1]) * 60 + int(parts[2])
        else:
            return 0 
    except:
        return 0

def main():
      
    input_url = input("请输入你要打开的网址：")
    driver,connector = create_browser()
    wait = WebDriverWait(driver, 10)

    if driver:
        try:
            # 访问页面
            driver.get(input_url)
            print("等待页面初始加载...")
            time.sleep(15)
            print(f"当前页面标题: {driver.title}")
            
            # 大循环：每一轮处理一节视频
            while True:
                # ---------- 修复1：正确切换iframe（原代码这里错得最严重） ----------
                driver.switch_to.default_content() # 每次先重置回主文档，避免上下文残留错
                try:
                    time.sleep(2)
                    driver.find_element(By.ID, "iframe").click()
                except (TimeoutException, NoSuchElementException):
                    print(f"⚠️ 找不到id为【{IFRAME_ID}】的视频iframe，请检查id是否正确，1秒后重试")
                    time.sleep(1)
                    continue
            
                wait.until(EC.frame_to_be_available_and_switch_to_it((By.ID, "iframe")))

# --------------------------
# 2. 第二步：切换到内层iframe（也已经帮你写好，直接用，不用改）
# --------------------------
                wait.until(EC.frame_to_be_available_and_switch_to_it((By.XPATH, "//iframe[contains(@class, 'ans-insertvideo-online')]")))

# --------------------------
# 3. 获取视频总时长文本
# --------------------------
                time.sleep(2)
                video_player = wait.until(EC.presence_of_element_located((By.ID, "video")))
# 移动鼠标到播放器，暂停0.5秒等控制栏渲染完成
                ActionChains(driver).move_to_element(video_player).pause(0.5).perform()
                total_time_element = wait.until(
                    EC.visibility_of_element_located((By.XPATH, total_time_xpath))
                    )
                total_time_text = total_time_element.text
                total_seconds = parse_time(total_time_text)    


                # ---------- 修复3：给进度检查加异常兜底，避免偶尔找不到闪退 ----------
                print("开始监控播放进度...")
                while True:
                    current_seconds = 0
                    try:
                        current_time_ele = wait.until(
                            EC.presence_of_element_located((By.XPATH, current_time_xpath))
                        )
                        current_time_text = current_time_ele.text
                        current_seconds = parse_time(current_time_text)

                        # 判断是否播放结束
                        if total_seconds <= end_threshold or (total_seconds - current_seconds) <= end_threshold:
                            print("✅ 视频已经播放结束！")
                            break
                        ActionChains(driver).move_to_element(video_player).pause(0.5).perform()
                        print(f"当前进度：{current_seconds}/{total_seconds}秒，继续播放...")
                        time.sleep(check_interval)
                    except Exception as e:
                        print(f"检查进度出错，1秒后重试：{str(e)[:40]}")
                        time.sleep(1)
                        continue
            
                # 播放完切回主文档，准备点下一节
                driver.switch_to.default_content()
                time.sleep(2) # 等界面响应

                # ---------- 点击下一节逻辑（保留原逻辑，优化异常捕获） ----------
                try:
                    next_btn = wait.until(EC.element_to_be_clickable((By.XPATH, NEXT_BTN_XPATH)))
                    next_btn.click()
                    print("✅ 已点击一级下一节，等待二级按钮弹出...")
                    time.sleep(1) # 等二级按钮弹出

                    # 检查二级下一节，不存在就跳过
                    try:
                        next_two_btn = wait.until(EC.element_to_be_clickable((By.XPATH, NEXT_TWO_XPATH)))
                        next_two_btn.click()
                        print("✅ 已点击二级下一节")
                    except (TimeoutException, NoSuchElementException):
                        print("ℹ️ 未找到二级下一节，直接加载新视频")
                
                except Exception as e:
                    print(f"ℹ️ 找不到下一节按钮：{str(e)[:50]}")
                    print("🎉 所有视频播放完成，任务结束！")
                    break

                time.sleep(2)

                try:
                    next_btn = wait.until(EC.element_to_be_clickable((By.XPATH, NEXT_BTN_XPATH)))
                    next_btn.click()
                    print("✅ 已点击一级下一节，等待二级按钮弹出...")
                    time.sleep(1) # 等二级按钮弹出

                    # 检查二级下一节，不存在就跳过
                    try:
                        next_two_btn = wait.until(EC.element_to_be_clickable((By.XPATH, NEXT_TWO_XPATH)))
                        next_two_btn.click()
                        print("✅ 已点击二级下一节")
                    except (TimeoutException, NoSuchElementException):
                        print("ℹ️ 未找到二级下一节，直接加载新视频")

                    print(f"等待{load_wait_time}秒加载新视频...\n")
                    time.sleep(load_wait_time)  

                # 找不到下一节说明已经是最后一节，任务结束
                except Exception as e:
                    print(f"ℹ️ 找不到下一节按钮：{str(e)[:50]}")
                    print("🎉 所有视频播放完成，任务结束！")
                    break
                
        finally:
            driver.quit()
            connector.close()
    else:
        print("浏览器连接失败")

if __name__ == "__main__":
    main()
