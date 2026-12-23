from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as w:
 browser=w.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1366,'height':930})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_default_timeout(8000)
 page.goto(Path('studio.url.txt').read_text())
 def button(text):page.get_by_role('button',name=text,exact=True).click()
 button('Story')
 button('घंटी का रहस्य · Hindi Piper')
 page.wait_for_function('document.querySelectorAll(".strip button").length===10')
 button('Next shot')
 page.wait_for_selector('.screen img')
 page.wait_for_function("document.querySelectorAll('.strip img[src^=blob]').length>=5")
 page.screenshot(path='Desktop.png')
 page.locator('.strip button').nth(7).click()
 assert page.get_by_label('Cat and bell insert').is_checked()
 button('Render')
 page.get_by_label('Mode',exact=True).select_option('Ultra')
 assert page.get_by_label('FPS',exact=True).input_value()=='30'
 assert page.get_by_label('Resolution',exact=True).input_value()=='1080'
 button('Scene')
 for width in (1024,768,390):
  page.set_viewport_size({'width':width,'height':844})
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
 page.evaluate('scrollTo(0,0)')
 page.wait_for_timeout(500)
 page.screenshot(path='Mobile.png')
 page=browser.new_page();page.set_content(Path('Review.html').read_text())
 assert 'Awaiting' in page.locator('output').inner_text()
 for el in page.locator('input[type=number]').all():el.fill('7')
 assert '70.0' in page.locator('output').inner_text()
 assert not errors,errors
 print('Workspace passed')
