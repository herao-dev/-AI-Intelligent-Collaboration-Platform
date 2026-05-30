"""UI test for TaskFlow frontend - tests routing, login, logout."""
import sys
from playwright.sync_api import sync_playwright

FRONTEND = "http://127.0.0.1:3000"
SCREENSHOTS = "E:/AAA/智能任务协作管理平台/screenshots"

def test():
    import os
    os.makedirs(SCREENSHOTS, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        # Capture console errors
        errors = []
        page.on("console", lambda msg: errors.append(f"[{msg.type}] {msg.text}") if msg.type == "error" else None)
        page.on("pageerror", lambda err: errors.append(f"PAGE_ERROR: {err}"))

        print("=" * 60)
        print("TEST 1: Visit root URL - should redirect to /login")
        print("=" * 60)
        page.goto(FRONTEND, wait_until="networkidle")
        page.wait_for_timeout(1000)
        page.screenshot(path=f"{SCREENSHOTS}/01_root.png", full_page=True)
        current_url = page.url
        print(f"  Current URL: {current_url}")
        # With no token, should be on /login
        has_login = "/login" in current_url or page.locator("text=登录").count() > 0 or page.locator("text=TaskFlow").count() > 0
        print(f"  Login page visible: {has_login}")

        print("\n" + "=" * 60)
        print("TEST 2: Login with admin/admin123")
        print("=" * 60)
        # Fill login form
        username_input = page.locator('input[placeholder="用户名"]')
        password_input = page.locator('input[placeholder="密码"]')
        if username_input.count() == 0:
            # Try alternative selectors
            username_input = page.locator('input').first
            password_input = page.locator('input[type="password"]').first
            print(f"  Found {page.locator('input').count()} inputs on page")

        username_input.fill("admin")
        password_input.fill("admin123")
        page.screenshot(path=f"{SCREENSHOTS}/02_login_filled.png", full_page=True)

        # Click login button
        login_btn = page.locator('button:has-text("登 录"), button:has-text("登录")').first
        if login_btn.count() == 0:
            login_btn = page.locator('button').last
        login_btn.click()

        page.wait_for_url("**/dashboard**", timeout=10000)
        page.wait_for_timeout(1000)
        page.screenshot(path=f"{SCREENSHOTS}/03_dashboard.png", full_page=True)
        print(f"  After login URL: {page.url}")
        print(f"  Dashboard content: {page.locator('text=仪表盘').count() > 0 or page.locator('text=任务状态分布').count() > 0}")

        print("\n" + "=" * 60)
        print("TEST 3: Navigate to Tasks page")
        print("=" * 60)
        # Click the tasks menu item
        tasks_menu = page.locator('li[role="menuitem"]:has-text("任务面板"), a:has-text("任务面板"), .el-menu-item:has-text("任务面板")')
        if tasks_menu.count() > 0:
            tasks_menu.first.click()
        else:
            page.goto(f"{FRONTEND}/tasks", wait_until="networkidle")
        page.wait_for_timeout(1500)
        page.screenshot(path=f"{SCREENSHOTS}/04_tasks.png", full_page=True)
        print(f"  Tasks page URL: {page.url}")
        # Check for kanban columns
        has_kanban = page.locator('text=待办').count() > 0 or page.locator('text=新建任务').count() > 0
        print(f"  Kanban board visible: {has_kanban}")

        print("\n" + "=" * 60)
        print("TEST 4: Navigate to AI Assistant page")
        print("=" * 60)
        assistant_menu = page.locator('li[role="menuitem"]:has-text("AI 助手"), a:has-text("AI 助手"), .el-menu-item:has-text("AI 助手")')
        if assistant_menu.count() > 0:
            assistant_menu.first.click()
        else:
            page.goto(f"{FRONTEND}/assistant", wait_until="networkidle")
        page.wait_for_timeout(1500)
        page.screenshot(path=f"{SCREENSHOTS}/05_assistant.png", full_page=True)
        print(f"  Assistant page URL: {page.url}")
        has_ai = page.locator('text=AI 智能助手').count() > 0 or page.locator('text=快捷指令').count() > 0 or page.locator('text=TaskFlow AI').count() > 0
        print(f"  AI Assistant visible: {has_ai}")

        print("\n" + "=" * 60)
        print("TEST 5: Logout redirect test")
        print("=" * 60)
        # Click user dropdown
        user_dropdown = page.locator('.user-info, .el-dropdown, span:has-text("admin")').first
        if user_dropdown.count() > 0:
            user_dropdown.click()
            page.wait_for_timeout(500)
        page.screenshot(path=f"{SCREENSHOTS}/06_dropdown.png", full_page=True)

        # Click logout
        logout_btn = page.locator('li:has-text("退出登录"), button:has-text("退出"), .el-dropdown-menu__item:has-text("退出")')
        if logout_btn.count() > 0:
            logout_btn.first.click()
        else:
            print("  Logout button not found in dropdown, trying direct navigation...")
            page.goto(f"{FRONTEND}/login", wait_until="networkidle")

        page.wait_for_timeout(1500)
        page.screenshot(path=f"{SCREENSHOTS}/07_after_logout.png", full_page=True)
        print(f"  After logout URL: {page.url}")
        on_login = "/login" in page.url
        print(f"  Redirected to login: {on_login}")

        # Summary
        print("\n" + "=" * 60)
        print("CONSOLE ERRORS:")
        print("=" * 60)
        for err in errors:
            print(f"  {err}")
        if not errors:
            print("  (none)")

        print("\n" + "=" * 60)
        print("SUMMARY")
        print("=" * 60)
        print(f"  Screenshots saved to: {SCREENSHOTS}")

        browser.close()

if __name__ == "__main__":
    test()
