from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as w:
 browser=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':390,'height':800})
 page.set_default_timeout(8000)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(Path('studio.url.txt').read_text())
 page.get_by_role('button',name='Story',exact=True).click()
 page.get_by_text('आम का चोर · V5 demo').click()
 page.wait_for_function('document.querySelectorAll(".strip button").length===8')
 page.locator('.strip button').nth(1).click()
 assert page.locator('[aria-label=camera]').input_value()=='shoulder'
 page.locator('[aria-label=camera]').select_option('still')
 page.get_by_text('Auto-direct scenes').click()
 page.wait_for_function('JSON.parse(localStorage.film).scenes[1].camera==="close"')
 page.get_by_text('Undo',exact=True).click()
 page.wait_for_function('JSON.parse(localStorage.film).scenes[1].camera==="still"')
 page.wait_for_selector('.screen img')
 assert page.evaluate('document.documentElement.scrollWidth<=390')
 assert not errors,errors
 print('Browser passed')
