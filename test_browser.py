import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':360,'height':740})
 page.set_default_timeout(30000)
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(sys.argv[1])
 page.get_by_label('Episode voice').select_option('eSpeak')
 page.get_by_text('Try a sample →',exact=True).click()
 page.locator('.screen img').wait_for()
 page.get_by_text('Browse cast & locations',exact=True).click()
 assert page.locator('.picker button').count()==21
 page.get_by_text('25 settings',exact=True).click()
 assert page.locator('.picker button').count()==25
 page.locator('.picker button').nth(2).click()
 page.get_by_text('+ Scene',exact=True).click()
 page.get_by_text('Undo',exact=True).click()
 page.get_by_text('Next · Render →',exact=True).first.click()
 page.get_by_label('Format').select_option('1:1')
 page.reload()
 page.get_by_label('Format').wait_for()
 assert page.get_by_label('Format').input_value()=='1:1'
 assert page.evaluate('document.documentElement.scrollWidth<=360')
 page.get_by_text('Test scene',exact=True).click()
 page.locator('.save').wait_for(timeout=120000)
 with page.expect_download() as pending:
  page.locator('.save').click()
 assert pending.value.path().stat().st_size>1000
 assert not errors,errors
 print('Browser check passed')
